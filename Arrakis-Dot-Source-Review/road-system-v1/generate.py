"""Arrakeen corridor starter. Python stdlib, no Blender imports or scene writes."""
import argparse, json, math
from pathlib import Path

def plus(a,b): return (a[0]+b[0],a[1]+b[1])
def sub(a,b): return (a[0]-b[0],a[1]-b[1])
def mul(a,s): return (a[0]*s,a[1]*s)
def norm(a): return math.hypot(*a)
def unit(a): return mul(a,1/norm(a))
def lerp(a,b,t): return plus(a,mul(sub(b,a),t))
def cross(a,b): return a[0]*b[1]-a[1]*b[0]

class Road:
    def __init__(self, controls):
        self.p=[]
        for i in range(161):
            t=i/160
            q=list(map(tuple,controls))
            while len(q)>1:q=[lerp(a,b,t) for a,b in zip(q,q[1:])]
            self.p.append(q[0])
        self.acc=[0.]
        for a,b in zip(self.p,self.p[1:]):
            d=norm(sub(a,b))
            if d<1e-6: raise ValueError("Road contains indistinguishable samples")
            self.acc.append(self.acc[-1]+d)
        self.length=self.acc[-1]
    def center(self,s):
        from bisect import bisect_right
        s=min(max(s,0),self.length)
        i=min(bisect_right(self.acc,s)-1,len(self.p)-2)
        return lerp(self.p[i],self.p[i+1],(s-self.acc[i])/(self.acc[i+1]-self.acc[i]))
    def at(self,s,offset=0):
        v=unit(sub(self.center(s+1),self.center(s-1)))
        return plus(self.center(s),(-v[1]*offset,v[0]*offset))

def overlap(a,b,eps=.02):
    for p in (a,b):
        for u,v in zip(p,p[1:]+p[:1]):
            e=unit(sub(v,u)); n=(-e[1],e[0])
            A=[x*n[0]+y*n[1] for x,y in a]; B=[x*n[0]+y*n[1] for x,y in b]
            if min(max(A),max(B))-max(min(A),min(B))<=eps:return False
    return True

def convex(p):
    turns=[cross(sub(b,a),sub(c,b)) for a,b,c in zip(p,p[1:]+p[:1],p[2:]+p[:2])]
    return min(turns)>1e-4 or max(turns)<-1e-4

def build(cfg):
    if not 10 <= cfg["clear_width_m"] <= 30: raise ValueError("Invalid public width")
    if len(cfg["routes"])!=2 or set(cfg["routes"])!={"gate","landing"}: raise ValueError("Both ceremonial approaches are required")
    lots=[]; routes=[]; services=[]; feeders=[]; stats={}
    edge=cfg["clear_width_m"]/2
    roof=edge+2.5
    depth=cfg["lot_depth_m"]
    if not 16<=depth<=40: raise ValueError("Invalid block depth")
    back=roof+depth
    for rid,control in cfg["routes"].items():
        road=Road(control)
        # The civic forecourt and end junction are intentionally not filled.
        start,stop=cfg["civic_reserve_m"],road.length-cfg["endpoint_reserve_m"]
        span=stop-start
        if span<150:raise ValueError(f"{rid}: road too short after reserves")
        n=max(1,round(span/28))
        size=span/n
        routes.append(dict(id=rid,width_m=cfg["clear_width_m"],centerline=road.p))
        occupied=0; market=0; uses={}
        for sign in (-1,1):
            services.append(dict(route=rid,side=sign,width_m=5,
                centerline=[road.at(lerp((start,0),(stop,0),j/80)[0],sign*(back+4)) for j in range(81)]))
            for i in range(n):
                a=start+i*size;b=start+(i+1)*size
                if i and i%6==0:
                    mid=a+2
                    a+=4
                    # Neighborhood feeder connects at the rear lane, not the public spine.
                    feeders.append(dict(route=rid,side=sign,width_m=4,
                        centerline=[road.at(mid,sign*(back+4)),road.at(mid,sign*(back+21)),road.at(mid+10,sign*(back+40))]))
                j=(i+(2 if sign>0 else 0))%9
                use={2:"inn",5:"watch",7:"guild_hall",8:"workshop"}.get(j,"market")
                # Customs-facing blocks have more open retail; no cargo in the arcade.
                if rid=="landing" and i>=n-2:use="market"
                occupied+=b-a
                market+=(b-a) if use=="market" else 0
                uses[use]=uses.get(use,0)+1
                face=lambda off:[road.at(a,sign*off),road.at(b,sign*off)]
                poly=face(roof)+face(back)[::-1]
                arcade=face(edge)+face(roof)[::-1]
                if not convex(poly) or not convex(arcade):raise ValueError(f"{rid} bay {i}: turn too tight")
                lots.append(dict(id=f"{rid}-{sign:+}-{i:02}",route=rid,side=sign,
                    ground_use=use,upper_use=("staff_rooms" if use=="watch" else "apartments"),
                    public_entry=road.at((a+b)/2,sign*roof),rear_entry=road.at((a+b)/2,sign*back),
                    footprint=poly,arcade=arcade,
                    frontage_m=round(b-a,2),floors=3+i%3))
        cover=occupied/(2*span)
        if cover<.9:raise ValueError(f"{rid}: frontage under 90%")
        if market/occupied<.5:raise ValueError(f"{rid}: less than half of frontage is market")
        stats[rid]=dict(length_m=round(road.length,1),frontage_percent=round(100*cover,1),
                        market_percent=round(100*market/occupied,1),ground_uses=uses)
    envelopes=[(q["id"],q["footprint"]) for q in lots]+[(q["id"]+" arcade",q["arcade"]) for q in lots]
    for i,(id_a,a) in enumerate(envelopes):
        for id_b,b in envelopes[i+1:]:
            if overlap(a,b):raise ValueError(f"Overlap: {id_a} / {id_b}; inspect road controls")
    return dict(units="meters",routes=routes,lots=lots,rear_service=services,
                neighborhood_feeders=feeders,summary=stats,
                limits=["Illustrative node positions, no terrain or aircraft checks.",
                        "Feeders end at candidate neighborhood connections, not verified network joins.",
                        "Frontage percentages exclude the civic and outer junction reserves."])

def draw(out,path):
    from xml.sax.saxutils import escape
    pts=[p for q in out["lots"] for p in q["footprint"]]
    lo=(-610,-180);hi=(660,390)
    # Fixed axes for the supplied sample, expand for a replacement configuration.
    lo=tuple(min(a,min(p[i] for p in pts)-65) for i,a in enumerate(lo))
    hi=tuple(max(a,max(p[i] for p in pts)+65) for i,a in enumerate(hi))
    s=min(890/(hi[0]-lo[0]),352/(hi[1]-lo[1]))
    def xy(p):return (45+(p[0]-lo[0])*s,466-(p[1]-lo[1])*s)
    def pts_str(ps):return " ".join("%.1f,%.1f"%xy(p) for p in ps)
    def line(ps,c,w,extra=""):return f'<polyline points="{pts_str(ps)}" fill="none" stroke="{c}" stroke-width="{w}" {extra}/>'
    def print_at(p,t,size=13):
        x,y=xy(p);return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="#513b2a">{escape(t)}</text>'
    colors=dict(market="#a25c35",inn="#b19469",watch="#633848",guild_hall="#938356",workshop="#937055")
    a=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 565" role="img" font-family="system-ui,sans-serif"><title>Arrakeen: paired ceremonial roads</title><rect width="1000" height="565" fill="#f3e7d1"/><rect width="1000" height="90" fill="#36281f"/><text x="32" y="31" fill="#dbb38c" font-size="13" letter-spacing="2">ARRAKEEN / ROAD SYSTEM TEST 01</text><text x="30" y="69" fill="#fff1d6" font-size="33" font-family="Georgia,serif">Two continuous roads to the civic core</text>']
    for q in out["rear_service"]:a.append(line(q["centerline"],"#745540",1.6,'stroke-dasharray="4 3"'))
    for q in out["neighborhood_feeders"]:a.append(line(q["centerline"],"#745540",1.4,'stroke-dasharray="2 3"'))
    for q in out["routes"]:
        p=q["centerline"];a.append(line(p,"#fff4d5",q["width_m"]*s))
        a.append(line(p,"#b96a41",1.6))
        a.append(print_at(plus(p[-1],(-52,-37) if q["id"]=="gate" else (-34,33)),("Wall gate" if q["id"]=="gate" else "Landing / customs"),14))
    for q in out["lots"]:
        a.append(f'<polygon points="{pts_str(q["footprint"])}" fill="{colors[q["ground_use"]]}" stroke="#5b4635" stroke-width=".35"/>')
        a.append(f'<polygon points="{pts_str(q["arcade"])}" fill="#493729" opacity=".75"/>')
    x,y=xy((0,0))
    a.extend([f'<circle cx="{x}" cy="{y}" r="8" fill="#493024"/>',print_at((18,-60),"Castle + Temple",15)])
    for i,(label,col) in enumerate(colors.items()):
        x=33+i*128;a.append(f'<rect x="{x}" y="501" width="13" height="10" fill="{col}"/><text x="{x+19}" y="511" font-size="12" fill="#513b2a">{label.replace("_"," ").title()}</text>')
    a.append('<text x="35" y="541" fill="#513b2a" font-size="12">Dark frontage: covered arcades. Dashed lines: rear service and neighborhood connections. All coordinates provisional.</text></svg>')
    path.write_text("".join(a),encoding="utf-8")

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--config",type=Path,required=True);ap.add_argument("--out",type=Path,required=True)
    args=ap.parse_args()
    cfg=json.loads(args.config.read_text(encoding="utf-8"));out=build(cfg)
    args.out.mkdir(parents=True,exist_ok=True)
    j=args.out/"Arrakeen-Corridors.json";v=args.out/"Arrakeen-Corridors.svg"
    if j.exists() or v.exists():raise FileExistsError("Use a fresh output directory")
    j.write_text(json.dumps(out,indent=2),encoding="utf-8");draw(out,v)
    print(json.dumps(out["summary"],indent=2))
if __name__=="__main__":main()

