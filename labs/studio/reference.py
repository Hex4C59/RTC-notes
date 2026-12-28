"""A test adapter for one viewer, with in-memory history. No tokens or devices."""
class Camera:
    def __init__(self,version):
        self.version=version
        self.active=None
        self.allowed=False
        self.revision=0
        self.history={}

    def update(self,view,request):
        speaking=(view["watch"] and view["publish"] and view["phase"]=="speaking"
                  and view["holder"]=="a" and view["grant"]>0)
        identity=(view["session"],view["grant"]) if speaking else None
        if identity!=self.active:
            self.active=identity
            self.allowed=False
            self.revision=0
        def result(code,replay=False):
            return {"code":code,"camera":self.allowed,"revision":self.revision,"replay":replay}
        if request is None:return result("observe")
        if self.version==1:return result("unsupported")
        who=request.get("actor")
        if who!="a":return result("denied")
        session=request.get("session")
        grant=request.get("grant")
        rev=request.get("revision")
        req=request.get("id")
        enabled=request.get("enabled")
        if not isinstance(req,str) or not req or type(enabled) is not bool or any(
                type(v) is not int or v<=0 for v in [session,grant,rev]):
            return result("invalid")
        key=(session,who,req)
        body=(grant,rev,enabled)
        if key in self.history:
            old,code=self.history[key]
            return result(code,True) if body==old else result("conflict")
        if (session,grant)!=self.active or rev<=self.revision:code="stale"
        else:
            self.revision=rev
            self.allowed=enabled
            code="ok"
        self.history[key]=(body,code)
        return result(code)

def diagnose(observation):
    # Return the first stage without positive evidence, never a guessed root cause.
    if not observation["watch"]:return "watch_denied"
    if observation["received_B"]==0:return "no_bytes"
    if observation["verified_pictures"]==0:return "no_verified_picture"
    if observation["submitted"]==0:return "no_submission"
    if observation["longest_gap_ms"] is not None and observation["longest_gap_ms"]>200:
        return "submission_gap"
    return "submitted_screen_unknown"
