from sentinelx.plugins.loader import load_plugins

plugins = load_plugins()

def run_plugins(context):
    for plugin in plugins:
        result = plugin.run(context)

        if result.get("blocked"):
            return result

    return {"blocked": False}
