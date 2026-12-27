"""Replace the generated snake with two pixel cats on the contribution route."""

from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET


CAT = '''<g class="s s0" aria-label="Pixel cat">
  <g transform="translate(-4 -8)" shape-rendering="crispEdges">
    <path fill="#6b3d22" d="M3 1h5v3h8V1h5v6h2v12h-3v5H6v-5H1V7h2z"/>
    <path fill="#f5ad55" d="M4 3h3v4h10V3h3v5h2v9h-3v5H7v-5H2V8h2z"/>
    <path fill="#e88080" d="M5 4h2v3H5zm12 0h2v3h-2z"/>
    <path fill="#c67d37" d="M10 7h2v4h-2zm4 0h2v3h-2z"/>
    <path fill="#fff1d6" d="M7 14h10v5H7zm2 5h6v3H9z"/>
    <path fill="#252525" d="M5 11h3v3H5zm11 0h3v3h-3zm-5 4h3v2h-3z"/>
    <path fill="#ffffff" d="M5 11h1v1H5zm11 0h1v1h-1z"/>
    <path fill="#6b3d22" d="M0 15h5v1H0zm19 0h5v1h-5zM7 22h4v2H7zm7 0h4v2h-4z"/>
    <path fill="none" stroke="#f5ad55" stroke-width="3" d="M19 20h5v-5h3v-4"/>
  </g>
</g>'''

SECOND_CAT = (CAT.replace('class="s s0"', 'class="s s3"')
              .replace('aria-label="Pixel cat"', 'aria-label="Gray pixel cat"')
              .replace('#6b3d22', '#404652')
              .replace('#f5ad55', '#b9c2d0')
              .replace('#c67d37', '#788394')
              .replace('#fff1d6', '#f4f6fa'))


def decorate(svg: str, dark: bool) -> str:
    """Create a second route and place scenery outside both cats' swept bounds."""
    route = re.search(r'@keyframes s0\{(.*?)\}\.s\.s0', svg).group(1)
    points = [(float(x), float(y)) for x, y in
              re.findall(r'translate\(([-\d.]+)px,([-\d.]+)px\)', route)]
    cells = [(float(x), float(y)) for x, y in
             re.findall(r'<rect class="c[^\"]*" x="([\d.]+)" y="([\d.]+)"', svg)]
    edge = max(x for x, _ in cells) - 2
    mirrored = re.sub(r'translate\(([-\d.]+)px,([-\d.]+)px\)',
                      lambda m: f'translate({edge-float(m[1]):g}px,{m[2]}px)', route)
    duration = int(re.search(r'animation:none linear (\d+)ms', svg).group(1))
    css = ('@keyframes cat-roam{' + mirrored + '}'
           f'.s.s3{{animation-name:cat-roam;animation-direction:reverse;animation-delay:-{int(duration*.37)}ms;'
           f'transform:translate({edge:g}px,-16px)}}')
    svg = svg.replace('</style>', css + '</style>')
    routes = [points, [(edge-x, y) for x, y in points]]
    boxes = []
    for path in routes:
        for (x1, y1), (x2, y2) in zip(path, path[1:] + path[:1]):
            boxes.append((min(x1,x2)-7, min(y1,y2)-11,
                          max(x1,x2)+26, max(y1,y2)+19))

    def clear(x, y):
        return all(x+24 < a or x > c or y+24 < b or y > d
                   for a,b,c,d in boxes)

    spots = []
    for x in range(80, int(edge)-30, 80):
        for y in (36, 60, 12):
            if clear(x,y) and all(abs(x-a)>55 for a,b in spots):
                spots.append((x,y))
                break
        if len(spots) == 5:
            break
    bg, line, ink, muted = (('#10151c','#303b49','#e6edf3','#9aa8b8') if dark
                            else ('#f6f8fa','#cbd3dd','#24292f','#576576'))
    width = int(edge) + 80
    svg = re.sub(r'viewBox="[^"]+" width="[^"]+" height="[^"]+"',
                 f'viewBox="-32 -88 {width} 304" width="{width}" height="304"',svg,count=1)
    frame = f'''<g id="playground-frame">
      <rect x="-31" y="-87" width="{width-2}" height="302" rx="8" fill="{bg}" stroke="{line}"/>
      <path d="M-31 -44H{width-33}M-31 132H{width-33}" stroke="{line}"/>
      <g font-family="Consolas,monospace" font-size="13" fill="{ink}">
        <text x="-12" y="-60" font-weight="700">FAITH.EXE / CAT PLAYGROUND</text>
        <text x="{width-52}" y="-60" text-anchor="end" fill="{muted}">TWO CATS / FREE ROAM</text>
        <text x="12" y="166" fill="#d38b40">ORANGE</text>
        <text x="98" y="166" fill="{muted}">+ GRAY</text>
        <text x="12" y="190" font-size="11" fill="{muted}">A little playground for a year of building.</text>
      </g>
      <g transform="translate({width-132} 154)" shape-rendering="crispEdges">
        <path fill="#bc8060" d="M0 16h44v10H0z"/><path fill="#71b8d5" d="M3 17h38v3H3z"/>
        <path fill="#c987a3" d="M62 6h14v3h4v14h-4v3H62v-3h-4V9h4z"/>
        <path fill="none" stroke="#edc5d8" d="m61 9 15 14m-17-9h20m-17 10 14-16"/>
      </g>
    </g>'''
    svg = svg.replace('</style>', '</style>' + frame, 1)
    scenery = '<g id="obstacles" shape-rendering="crispEdges">'
    for i,(x,y) in enumerate(spots):
        if i % 2 == 0:
            shape = ('<rect width="24" height="24" fill="#94623f"/>'
                     '<path d="M2 2h20v20H2zM3 3l18 18M21 3 3 21" fill="none" stroke="#d6a16a" stroke-width="2"/>')
        else:
            shape = ('<path fill="#5a9d77" d="M10 0h4v12h-4zM4 4h6v4H4zm10-2h6v5h-6z"/>'
                     '<path fill="#bd7856" d="M4 12h16v4h-2v8H6v-8H4z"/>'
                     '<path fill="#e7a57b" d="M4 12h16v3H4z"/>')
        scenery += f'<g transform="translate({x} {y})">{shape}</g>'
    scenery += '</g>'
    # Remove the generator's eaten-cell progress strip in favor of the scene footer.
    svg = re.sub(r'<rect class="u [^>]+/>','',svg)
    svg = svg.replace(CAT, scenery + CAT, 1)
    return svg


def convert(source: Path) -> Path:
    svg = source.read_text(encoding="utf-8")
    # Fail clearly if a future generator changes its head markup.
    if '.s.s3{' not in svg:
        raise ValueError(f"Missing follower animation in {source}")
    svg, count = re.subn(r'<rect\b[^>]*class="s s0"[^>]*/>', CAT + SECOND_CAT, svg)
    if count != 1:
        raise ValueError(f"Expected exactly one snake head in {source}, got {count}")
    svg = re.sub(r'<rect\b[^>]*class="s s\d+"[^>]*/>', '', svg)
    svg = svg.replace('<desc>', '<title>Contribution cats</title><desc>Orange and gray pixel cats explore the contribution grid. ' , 1)
    svg = svg.replace('</style>', '@media(prefers-reduced-motion:reduce){.s,.c,.u{animation:none!important}}</style>')
    svg = decorate(svg, 'dark' in source.name)
    ET.fromstring(svg)
    target = source.with_name(source.name.replace('snake', 'cat'))
    target.write_text(svg, encoding="utf-8")
    return target


if __name__ == '__main__':
    for filename in sys.argv[1:]:
        print(convert(Path(filename)))
