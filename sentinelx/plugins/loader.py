import importlib

PLUGIN_LIST = [
    "plugins.pii_detector.PIIDetector",
    "plugins.injection_guard.InjectionGuard"
]

def load_plugins():
    instances = []

    for path in PLUGIN_LIST:
        module_path, class_name = path.rsplit(".", 1)
        module = importlib.import_module(module_path)
        cls = getattr(module, class_name)

        instances.append(cls())

    return instances
