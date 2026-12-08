W,H=1280,560
T="#0F766E";A="#D97706";D="#081C24";G="#3F5B58";TINT="#ECF7F5"
o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI,Arial,sans-serif">',
f'<rect width="{W}" height="{H}" fill="#fff"/>',
f'<defs><marker id="a" markerWidth="14" markerHeight="14" refX="7.5" refY="4.5" viewBox="0 0 12 12" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L12,6 L0,12 z" fill="{T}"/></marker>'
f'<marker id="b" markerWidth="14" markerHeight="14" refX="7.5" refY="4.5" viewBox="0 0 12 12" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L12,6 L0,12 z" fill="{A}"/></marker></defs>',
f'<text x="40" y="38" font-family="Consolas,monospace" font-size="13" fill="{A}" letter-spacing="2">SERVER ROOM ENVIRONMENT MONITOR</text>',
f'<text x="40" y="70" font-size="28" font-weight="700" fill="{D}">Sensor reading to stored record and email alert</text>']
def box(x,y,w,h,t1,t2,c=T):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{TINT}" stroke="{c}" stroke-width="2.5"/>')
    o.append(f'<text x="{x+w/2}" y="{y+h/2-4}" text-anchor="middle" font-size="18" font-weight="700" fill="{D}">{t1}</text>')
    o.append(f'<text x="{x+w/2}" y="{y+h/2+20}" text-anchor="middle" font-size="14" fill="{G}">{t2}</text>')
def arr(x1,y1,x2,y2,c=T,m="a"):
    o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="3" marker-end="url(#{m})"/>')
box(40,230,200,100,"Sensor","Python on a laptop")
box(360,230,200,100,"AWS IoT Core","Thing + device policy")
box(680,120,240,100,"Storage rule","every reading")
box(680,340,240,100,"Alert rule","only out of range",A)
box(1010,120,230,100,"DynamoDB","sensorId + timestamp")
box(1010,340,230,100,"SNS topic","email subscription",A)
arr(240,280,360,280)
arr(560,260,680,175)
arr(560,300,680,390,A,"b")
arr(920,170,1010,170)
arr(920,390,1010,390,A,"b")
o.append(f'<text x="300" y="258" text-anchor="middle" font-size="13" fill="{G}">MQTT</text>')
o.append(f'<text x="300" y="312" text-anchor="middle" font-size="13" fill="{G}">mutual TLS</text>')
# legend
o.append(f'<line x1="40" y1="470" x2="1240" y2="470" stroke="#C9DAD7"/>')
o.append(f'<text x="40" y="498" font-size="14" fill="{G}">Teal path stores data. Amber path alerts. The device certificate can only connect as its own client ID and publish to its own topic.</text>')
o.append(f'<text x="40" y="524" font-size="14" fill="{G}">Readings expire from the table after 30 days (TTL). Deployed from one CloudFormation template; the certificate is created separately and never committed.</text>')
o.append(f'<text x="40" y="548" font-size="12" fill="{G}">© 2026 Reinmar Von Landicho. Created with Claude. Illustration, not a screenshot.</text>')
o.append('</svg>')
open("architecture.svg","w").write("\n".join(o))
