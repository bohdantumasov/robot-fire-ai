"""D* Lite on a four-connected grid; changed cells update affected vertices."""
import heapq,math
INF=math.inf
class DStarLite:
    def __init__(self,width,height,start,goal,blocked=()):
        self.w=width;self.h=height;self.start=start;self.last=start;self.goal=goal;self.blocked=set(blocked);self.g={};self.rhs={goal:0};self.km=0;self.heap=[];self.keys={};self.push(goal)
    def neighbors(self,u):
        x,y=u;return [(a,b) for a,b in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)) if 0<=a<self.w and 0<=b<self.h]
    def cost(self,a,b):return INF if a in self.blocked or b in self.blocked else 1
    def gval(self,u):return self.g.get(u,INF)
    def rval(self,u):return self.rhs.get(u,INF)
    def key(self,u):
        v=min(self.gval(u),self.rval(u));return (v+abs(self.start[0]-u[0])+abs(self.start[1]-u[1])+self.km,v)
    def push(self,u):
        k=self.key(u);self.keys[u]=k;heapq.heappush(self.heap,(k,u))
    def top(self):
        while self.heap and self.keys.get(self.heap[0][1])!=self.heap[0][0]:heapq.heappop(self.heap)
        return self.heap[0][0] if self.heap else (INF,INF)
    def update(self,u):
        if u!=self.goal:self.rhs[u]=min((self.cost(u,v)+self.gval(v) for v in self.neighbors(u)),default=INF)
        self.keys.pop(u,None)
        if self.gval(u)!=self.rval(u):self.push(u)
    def compute(self):
        while self.top()<self.key(self.start) or self.rval(self.start)!=self.gval(self.start):
            if not self.heap:break
            old,u=heapq.heappop(self.heap);self.keys.pop(u,None)
            if old<self.key(u):self.push(u)
            elif self.gval(u)>self.rval(u):
                self.g[u]=self.rval(u)
                for v in self.neighbors(u):self.update(v)
            else:
                self.g[u]=INF
                for v in [u,*self.neighbors(u)]:self.update(v)
    def change(self,cell,blocked=True):
        if blocked:self.blocked.add(cell)
        else:self.blocked.discard(cell)
        for v in [cell,*self.neighbors(cell)]:self.update(v)
    def move_start(self,u):
        self.km+=abs(self.last[0]-u[0])+abs(self.last[1]-u[1]);self.last=self.start=u
    def path(self):
        if self.start in self.blocked or self.goal in self.blocked:return []
        self.compute();u=self.start;path=[u]
        while u!=self.goal:
            if self.gval(u)==INF:return []
            v=min(self.neighbors(u),key=lambda v:self.cost(u,v)+self.gval(v),default=None)
            if v is None or v in path or self.cost(u,v)+self.gval(v)==INF:return []
            path.append(v);u=v
        return path
