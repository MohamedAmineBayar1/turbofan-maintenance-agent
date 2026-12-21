"""Run the six fleet tools over stdio."""

from contextlib import closing

from mcp.server.fastmcp import FastMCP

from tma import db, tools


class FleetServer(FastMCP):
    async def call_tool(self, name, arguments):
        # FastMCP can reject missing or malformed inputs before Python dispatch.
        request = {"arguments": arguments, "handled": False}
        token = tools.request_audit.set(request)
        try:
            return await super().call_tool(name, arguments)
        except Exception as exc:
            if not request["handled"]:
                db.DATABASE.parent.mkdir(parents=True, exist_ok=True)
                with closing(db.connect(db.DATABASE)) as connection, connection:
                    db.audit(connection, name, arguments, {"error": str(exc)})
            raise
        finally:
            tools.request_audit.reset(token)


server = FleetServer("Turbofan maintenance")
for function in (
    tools.get_engine_status,
    tools.get_sensor_history,
    tools.predict_rul,
    tools.search_manual,
    tools.get_maintenance_history,
    tools.create_work_order,
):
    server.add_tool(function)


if __name__ == "__main__":
    # Load native dependencies before AnyIO starts a blocking stdin reader.
    # On Windows, loading BLAS during the first joblib unpickle can deadlock.
    import fastembed  # noqa: F401
    import sklearn.preprocessing  # noqa: F401

    server.run(transport="stdio")
