G="#0b3a26"; L="#C8F31D"
toes=[(126,266,66),(236,150,60),(366,150,60),(476,266,66)]
pad="M112,470 C104,410 150,385 205,372 C232,300 370,300 397,372 C452,385 498,410 490,470 Z"
sole="M150,510 L462,510 C468,600 452,660 458,740 C466,860 440,958 318,962 C205,966 180,880 182,800 C184,700 152,640 150,510 Z"
chev=[(310,566+i*84) for i in range(4)]
def shapes(fill,stroke=None,w=0):
    s=f'fill="{fill}"'+(f' stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round"' if stroke else '')
    o=''.join(f'<circle cx="{x}" cy="{y}" r="{r}" {s}/>' for x,y,r in toes)
    o+=f'<path d="{pad}" {s}/><path d="{sole}" {s}/>'
    o+=f'<rect x="170" y="440" width="270" height="90" {s}/>'  # bridge
    o+=f'<circle cx="301" cy="250" r="60" {s}/>'
    return o
def svg(cut=False):
    body=''
    if cut: body+=shapes("#ffffff","#ffffff",112)
    body+=shapes(G,G,80)
    body+=''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{L}"/>' for x,y,r in toes)
    body+=f'<path d="{pad}" fill="{L}"/><path d="{sole}" fill="{L}"/>'
    body+=''.join(f'<polyline points="{x-108},{y+58} {x},{y} {x+108},{y+58}" fill="none" stroke="{G}" stroke-width="50" stroke-linejoin="miter" stroke-linecap="butt"/>' for x,y in chev)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -40 722 1100" width="722" height="1100"><g transform="translate(0,2)">{body}</g></svg>'
open('RunFurever-Paw-Sticker.svg','w').write(svg())
open('RunFurever-Paw-Sticker-with-white-border.svg','w').write(svg(True))
