"""确定性事件模型：会话代次、过期回调、停止与释放，不创建真实线程或设备。"""
import json

class Resource:
    def __init__(self, owner):
        self.owner, self.closed = owner, False
    def close(self):
        self.closed = True

class Session:
    def __init__(self):
        self.generation, self.state = 0, 'idle'
        self.resource = None
        self.log = []
    def begin(self):
        if self.state != 'idle':
            raise ValueError('stop current session before begin')
        self.generation += 1
        self.state = 'starting'
        self.log.append(['begin', self.generation])
        return self.generation
    def ready(self, token, resource):
        if token != self.generation or self.state != 'starting':
            resource.close()
            self.log.append(['reject_and_release_stale', token])
            return
        self.resource, self.state = resource, 'running'
        self.log.append(['ready', token])
    def stop(self):
        self.state = 'closing'
        if self.resource:
            self.resource.close()
            self.resource = None
        self.state = 'idle'
        self.log.append(['stop', self.generation])

if __name__ == '__main__':
    session = Session()
    old = session.begin()
    session.stop()
    current = session.begin()
    stale_resource = Resource(old)
    session.ready(old, stale_resource)  # 旧异步结果在重建后才返回。
    new_resource = Resource(current)
    session.ready(current, new_resource)
    duplicate = Resource(current)
    session.ready(current, duplicate)  # 同一轮重复完成也不重复安装资源。
    before = dict(state=session.state, owner=session.resource.owner,
                  stale_closed=stale_resource.closed, duplicate_closed=duplicate.closed)
    session.stop()
    print(json.dumps(dict(log=session.log, before_stop=before,
                          after_stop=dict(state=session.state, current_closed=new_resource.closed)), indent=2))
