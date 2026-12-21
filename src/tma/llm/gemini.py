import os

import httpx
from google import genai
from google.genai import types

from . import Call, Observation, ProviderError, Reply, Usage


def contents(messages):
    turns = []
    for msg in messages:
        if isinstance(msg, Reply):
            turns.append(
                msg.native or types.ModelContent(parts=[types.Part(text=msg.text)])
            )
        elif isinstance(msg, Observation):
            part = types.Part.from_function_response(
                name=msg.name, response={"data": msg.data}
            )
            # Gemini groups parallel function responses in one user turn.
            if turns[-1].role != "user":
                turns.append(types.Content(role="user", parts=[]))
            turns[-1].parts.append(part)
        else:
            turns.append(types.UserContent(parts=[types.Part(text=msg)]))
    return turns


class Gemini:
    @property
    def model(self):
        return os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    async def generate(self, system, messages, tools):
        key = os.getenv("GEMINI_API_KEY")
        if not key:
            raise ProviderError("GEMINI_API_KEY is missing")
        options = types.HttpOptions(
            timeout=90000, retry_options=types.HttpRetryOptions(attempts=1)
        )
        config = types.GenerateContentConfig(
            system_instruction=system,
            tools=[
                types.Tool(
                    function_declarations=[
                        types.FunctionDeclaration(
                            name=t["name"],
                            description=t["description"],
                            parameters_json_schema=t["parameters"],
                        )
                        for t in tools
                    ]
                )
            ],
            automatic_function_calling=types.AutomaticFunctionCallingConfig(
                disable=True
            ),
            temperature=0,
        )
        try:
            with genai.Client(api_key=key, http_options=options) as client:
                async with client.aio as api:
                    response = await api.models.generate_content(
                        model=self.model,
                        contents=contents(messages),
                        config=config,
                    )
        except genai.errors.APIError as exc:
            raise ProviderError(f"Gemini HTTP {exc.code}") from None
        except (httpx.HTTPError, TimeoutError, ValueError, OSError):
            raise ProviderError("Gemini request failed") from None
        if not response.candidates or not response.candidates[0].content:
            raise ProviderError("Gemini returned no answer")
        turn = response.candidates[0].content
        usage = response.usage_metadata
        reply = Reply(native=turn)
        if usage:
            reply.usage = Usage(
                input_tokens=usage.prompt_token_count,
                output_tokens=usage.candidates_token_count,
                total_tokens=usage.total_token_count,
            )
        for part in turn.parts or []:
            if fc := part.function_call:
                reply.calls.append(Call(fc.name, dict(fc.args or {})))
            elif part.text and not part.thought:
                reply.text += part.text
        return reply
