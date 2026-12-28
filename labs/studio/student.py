"""Implement these two public entry points. The runner never opens a camera."""
class Camera:
    def __init__(self,version):
        self.version=version
    def update(self,view,request):
        # view: Go test snapshot for viewer a. request: None or a separate video command.
        return {"code":"todo","camera":False,"revision":0,"replay":False}

def diagnose(observation):
    return "todo"
