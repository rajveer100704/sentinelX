from sentinelx.core.strategies import select_model

def route_request(query: str):
    return select_model(query)
