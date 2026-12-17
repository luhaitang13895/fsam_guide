#!/usr/bin/env python3
"""
FSAM CNC programming guide - local website.

Run:   python fsam_guide_site.py
Open:  http://localhost:8000

Uses only the Python standard library. Press Ctrl+C to stop.
Optional: python fsam_guide_site.py 8080   (choose another port)
"""

import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000

CSS = """
:root { --bg:#f7f7f5; --fg:#1d1d1b; --muted:#666; --line:#ddd; --accent:#1f5fa8; --code:#eef1f5; --warn:#fff4e0; }
* { box-sizing: border-box; }
body { margin:0; font:16px/1.55 -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif; background:var(--bg); color:var(--fg); }
nav { position:fixed; top:0; left:0; bottom:0; width:240px; padding:20px 16px; border-right:1px solid var(--line); background:#fff; overflow-y:auto; }
nav h1 { font-size:17px; margin:0 0 14px; }
nav a { display:block; color:var(--fg); text-decoration:none; padding:5px 8px; border-radius:5px; font-size:14px; }
nav a:hover { background:var(--code); }
nav a.calc { margin-top:10px; background:var(--accent); color:#fff; font-weight:600; }
main { margin-left:240px; padding:28px 44px 80px; max-width:1050px; }
h2 { margin-top:48px; padding-top:12px; border-top:1px solid var(--line); }
h3 { margin-top:28px; }
code { background:var(--code); padding:1px 5px; border-radius:4px; font-size:0.92em; }
pre { background:#1e2329; color:#e6e6e6; padding:14px 16px; border-radius:8px; overflow-x:auto; font-size:13.5px; line-height:1.45; }
pre code { background:none; padding:0; color:inherit; }
.formula { background:#fff; border:1px solid var(--line); border-left:4px solid var(--accent); padding:10px 14px; margin:12px 0; font-family:Georgia, serif; font-size:17px; }
table { border-collapse:collapse; width:100%; margin:12px 0; background:#fff; font-size:14.5px; }
th, td { border:1px solid var(--line); padding:7px 10px; text-align:left; vertical-align:top; }
th { background:#f0f0ee; }
.note { background:var(--warn); border:1px solid #f0d9a8; padding:10px 14px; border-radius:6px; margin:12px 0; }
.check li { list-style:none; margin-left:-20px; }
.check li::before { content:"\\2610  "; }
/* calculator */
.calcgrid { display:grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap:12px 20px; background:#fff; border:1px solid var(--line); padding:16px; border-radius:8px; }
.calcgrid label { display:block; font-size:13px; color:var(--muted); }
.calcgrid input { width:100%; padding:6px 8px; font-size:15px; border:1px solid #bbb; border-radius:5px; }
.results { display:grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap:8px; margin:14px 0; }
.results div { background:#fff; border:1px solid var(--line); border-radius:6px; padding:8px 10px; }
.results b { display:block; font-size:18px; }
.results span { font-size:12.5px; color:var(--muted); }
button { background:var(--accent); color:#fff; border:0; padding:8px 14px; border-radius:6px; font-size:14px; cursor:pointer; }
button.secondary { background:#555; }
@media (max-width: 800px) { nav { position:static; width:auto; } main { margin-left:0; padding:20px; } }
"""

NAV = [
    ("overview", "Overview"),
    ("setup", "Machine setup and zeros"),
    ("syntax", "Syntax reference"),
    ("units", "Units and feeds"),
    ("variables", "Variables and loops"),
    ("calculations", "Calculations"),
    ("anatomy", "Program anatomy"),
    ("templates", "Templates"),
    ("edits", "Common edits"),
    ("checklist", "Pre-run checklist"),
    ("verify", "Still to verify"),
]

SINGLE_TEMPLATE = """N000 LPA{}
N000 G36 O$R1$ D&lt;ZSTART&gt;
N000 G36 O$R2$ D&lt;PSTART&gt;
N000 G36 D3
N000 G90
N000 M4 K&lt;RPM&gt;
N000 G04 T6
N000 G01 X0 Y0.5 F500/60
N000 G01 X0 Y0 F500/60

N000 G01 Z$R1$ F3/60
N000 G01 P$R2$ FP3/60
N000 FP0

N000 G75
N000 G37 O$R1$ D1
N000 G37 O$R2$ D-&lt;FILL&gt;
N000 G01 Z$R1$ P$R2$ F&lt;FSTEP&gt;/60

N000 G75
N000 G37 O$R2$ D-&lt;EXTRA&gt;
N000 G01 P$R2$ FP&lt;RODSPD&gt;/60
N000 FP0

N000 G75
N000 G37 O$R2$ D-&lt;ROD&gt;
N000 G01 X0 Y&lt;LENGTH&gt; P$R2$ F&lt;TRAV&gt;/60

N000 G04 T3
N000 G91
N000 G01 Z10 F100/60
N000 G01 Z50 F500/60
N000 G04 T30
N000 M5
N000 G90
N000 M30"""

MULTI_TEMPLATE = """N000 LPA{}
N000 G36 O$R1$ D&lt;ZSTART&gt;
N000 G36 O$R2$ D&lt;PSTART&gt;
N000 G36 D&lt;COUNT&gt;
N000 G90
N000 M4 K&lt;RPM&gt;
N000 G04 T6
N000 G01 X0 Y0.5 F500/60
N000 G01 X0 Y0 F500/60

N000 G01 Z$R1$ F3/60
N000 G01 P$R2$ FP3/60
N000 FP0

N000 G75
N000 G37 O$R1$ D1
N000 G37 O$R2$ D-&lt;FILL&gt;
N000 G01 Z$R1$ P$R2$ F&lt;FSTEP&gt;/60
N000 G75
N000 G37 O$R2$ D-&lt;ROD&gt;
N000 G01 X0 Y&lt;LENGTH&gt; P$R2$ F&lt;TRAV&gt;/60

N110 G75
N000 G37 O$R1$ D1
N000 G37 O$R2$ D-&lt;FILL2&gt;
N000 G01 Z$R1$ P$R2$ F&lt;FSTEP2&gt;/60
N000 G75
N000 G37 O$R2$ D-&lt;ROD&gt;
N000 G01 X0 Y0 P$R2$ F&lt;TRAV&gt;/60

N000 G75
N000 G37 O$R1$ D1
N000 G37 O$R2$ D-&lt;FILL2&gt;
N000 G01 Z$R1$ P$R2$ F&lt;FSTEP2&gt;/60
N000 G75
N000 G37 O$R2$ D-&lt;ROD&gt;
N000 G01 X0 Y&lt;LENGTH&gt; P$R2$ F&lt;TRAV&gt;/60

N000 G75
N000 G37 D-1
N000 G20 L110

N000 G04 T3
N000 G91
N000 G01 Z10 F100/60
N000 G01 Z50 F500/60
N000 G04 T30
N000 M5
N000 G90
N000 M30"""


def quick_table():
    rows = []
    for r in (11, 12, 13, 14, 15):
        rows.append(
            f"<tr><td>{r}</td>"
            f"<td><code>D-{r*50/45:.2f}</code></td>"
            f"<td><code>D-{r*69.5/45:.2f}</code></td>"
            f"<td><code>D-{r*126/45:.2f}</code></td>"
            f"<td><code>F{r/7.5:.2f}/60</code></td>"
            f"<td>{7.5/r*60:.0f} s</td></tr>"
        )
    return "\n".join(rows)


GUIDE = f"""
<h1 style="margin-top:0">FSAM CNC programming guide</h1>
<p style="color:var(--muted)">As of 17 Dec 2026</p>

<section id="overview">
<h2>Overview</h2>
<p>The friction stir additive machine runs programs written in <b>CODESYS SoftMotion CNC</b>, a DIN 66025 G-code dialect. It is not Fanuc or Siemens: speeds are in units per <b>second</b>, variables are written <code>$name$</code>, and loops use <code>G36</code>/<code>G37</code>/<code>G20</code>. The Siemens pages in the machine manual describe the base control and do not match this syntax.</p>
<table>
<tr><th>Axis</th><th>What it does</th><th>Positive direction</th></tr>
<tr><td>X, Y</td><td>Moves the deposit along the part</td><td>Per machine</td></tr>
<tr><td>Z</td><td>Tool height above the substrate</td><td>Up</td></tr>
<tr><td>P</td><td>Pusher that drives the feed rod down through the tool</td><td>Up (more negative = more rod pushed)</td></tr>
<tr><td>Spindle</td><td>Rotates the tool and rod</td><td>Set by M4 (CCW)</td></tr>
</table>
<p>Worked values throughout use the December 2026 single-line program: 50 mm line, 45 mm/min traverse, 14 mm/min rod, traverse at Z 10.</p>
</section>

<section id="setup">
<h2>Machine setup and zeros</h2>
<p>Every position in a program is absolute, measured from these zeros, so they must be set the same way every time.</p>
<ul>
<li><b>Z = 0:</b> tool tip touching the substrate.</li>
<li><b>P = 0:</b> pusher touching the top of the feed rod, with the bottom of the rod touching the plate, at Z = 0.</li>
</ul>
<p>P rides on the Z axis. Raising Z lifts the rod with it, while the P readout stays the same. Where the rod tip sits is always:</p>
<div class="formula">Rod tip above plate = Z + P</div>
<table>
<tr><th>Z</th><th>P</th><th>Rod tip above plate</th></tr>
<tr><td>0</td><td>0</td><td>0 mm (touching, the zero setup)</td></tr>
<tr><td>9</td><td>0</td><td>9 mm</td></tr>
<tr><td>9</td><td>&minus;7</td><td>2 mm</td></tr>
<tr><td>9</td><td>&minus;9</td><td>0 mm (touching)</td></tr>
</table>
<p><b>Rule:</b> for the rod to just touch the plate at the start, the program's P start value must equal minus its Z start value (Z 9 &rarr; P &minus;9).</p>
<h3>Jogging to the start position</h3>
<ol>
<li>Set the zeros at Z 0 as above.</li>
<li>Jog <b>Z up first</b> to the program's Z start (for example 9).</li>
<li>Jog P down to leave a gap under the rod, for example P &minus;7 for a 2 mm gap at Z 9.</li>
<li>Jog X and Y to the start point (X0 Y0).</li>
<li>Check the gap under the rod with a feeler gauge. If it is not about 2 mm, the rod has slipped and the zero needs resetting.</li>
</ol>
<div class="note">Never jog P negative while Z is at 0: that pushes the rod into the plate.<br>
Do not start with the rod touching the plate. The spindle starts before the X/Y move to the start point, so a touching rod would be dragged across the plate while spinning.</div>
</section>

<section id="syntax">
<h2>Syntax reference</h2>
<p>Each line is one block: a block number, then a code and its words, for example <code>N000 G01 X0 Y50 P$R2$ F45/60</code>. Blank lines are allowed and ignored.</p>
<h3>Codes</h3>
<table>
<tr><th>Code</th><th>Example</th><th>Meaning</th></tr>
<tr><td><code>N</code></td><td><code>N000</code>, <code>N110</code></td><td>Block number. Ignored, except as a jump target. Many lines can share <code>N000</code>; give a jump target its own number.</td></tr>
<tr><td><code>LPA{{}}</code></td><td><code>LPA{{}}</code></td><td>Calls a machine subroutine named LPA. Defined in the machine's CODESYS project; keep it as the first line.</td></tr>
<tr><td><code>G90</code></td><td><code>G90</code></td><td>Absolute mode: positions measured from the zeros. Stays on until <code>G91</code>.</td></tr>
<tr><td><code>G91</code></td><td><code>G91</code></td><td>Incremental mode: values are distances from the current position. Stays on until <code>G90</code>.</td></tr>
<tr><td><code>G01</code></td><td><code>G01 Z10 F100/60</code></td><td>Straight move at feed rate F.</td></tr>
<tr><td><code>G04</code></td><td><code>G04 T6</code></td><td>Dwell: wait T seconds.</td></tr>
<tr><td><code>G36</code></td><td><code>G36 O$R1$ D9</code></td><td>Set variable: R1 = 9. Without <code>O</code>, sets the hidden loop counter.</td></tr>
<tr><td><code>G37</code></td><td><code>G37 O$R2$ D-7.5</code></td><td>Add to variable: R2 = R2 &minus; 7.5. Without <code>O</code>, changes the loop counter.</td></tr>
<tr><td><code>G20</code></td><td><code>G20 L110</code></td><td>Jump to block N110 if the loop counter is not 0.</td></tr>
<tr><td><code>G75</code></td><td><code>G75</code></td><td>Wait until all earlier moves have finished before reading on.</td></tr>
<tr><td><code>FP0</code></td><td><code>FP0</code></td><td>Clears the P-only speed so P follows the path again.</td></tr>
<tr><td><code>M4</code></td><td><code>M4 K800</code></td><td>Spindle on, counter-clockwise, K = RPM.</td></tr>
<tr><td><code>M5</code></td><td><code>M5</code></td><td>Spindle off.</td></tr>
<tr><td><code>M30</code></td><td><code>M30</code></td><td>End of program.</td></tr>
</table>
<h3>Words</h3>
<table>
<tr><th>Word</th><th>Meaning</th></tr>
<tr><td><code>X</code> <code>Y</code> <code>Z</code></td><td>Target position in mm (absolute in G90).</td></tr>
<tr><td><code>P</code></td><td>Target position of the rod pusher in mm. More negative = more rod pushed.</td></tr>
<tr><td><code>F</code></td><td>Feed along the X/Y/Z path, in <b>mm per second</b>. Write <code>F45/60</code> for 45 mm/min.</td></tr>
<tr><td><code>FP</code></td><td>Speed of P on its own, in mm/s. Needed for moves where only P moves.</td></tr>
<tr><td><code>K</code></td><td>Parameter for an M code (spindle RPM in <code>M4</code>).</td></tr>
<tr><td><code>T</code></td><td>Time in seconds for <code>G04</code>.</td></tr>
<tr><td><code>O</code></td><td>The variable a <code>G36</code>/<code>G37</code> changes, written <code>O$R1$</code>.</td></tr>
<tr><td><code>D</code></td><td>The value <code>G36</code> sets or <code>G37</code> adds.</td></tr>
<tr><td><code>L</code></td><td>Jump target for <code>G20</code>.</td></tr>
<tr><td><code>$R1$</code></td><td>Insert the value of variable R1 here.</td></tr>
<tr><td><code>( &hellip; )</code></td><td>Comment. Accepted by CODESYS, but untested on this machine: remove comments before loading until confirmed.</td></tr>
</table>
<p>Arithmetic is allowed inside a word: <code>F45/60</code> = 0.75 mm/s.</p>
</section>

<section id="units">
<h2>Units and feeds</h2>
<p>All distances are in mm and all speeds in <b>mm per second</b>. Write every speed as mm/min divided by 60: <code>F45/60</code> = 45 mm/min.</p>
<h3>How the rod speed is set</h3>
<p>P is not counted in the path length. In a move with X, Y or Z, <code>F</code> applies to the X/Y/Z distance only, and P travels its distance in the same time. So <b>the rod speed is set by how much rod you push per move, not by a speed word.</b></p>
<table>
<tr><th>Move type</th><th>Example</th><th>What sets each speed</th></tr>
<tr><td>P only</td><td><code>G01 P$R2$ FP3/60</code></td><td><code>FP</code> = rod speed directly (3 mm/min). Follow with <code>FP0</code>.</td></tr>
<tr><td>Z + P (step-up)</td><td><code>G01 Z$R1$ P$R2$ F1.87/60</code></td><td><code>F</code> = Z speed. Rod speed = Z speed &times; rod distance &divide; Z distance.</td></tr>
<tr><td>X/Y + P (traverse)</td><td><code>G01 X0 Y50 P$R2$ F45/60</code></td><td><code>F</code> = traverse speed. Rod speed = traverse speed &times; rod distance &divide; line length.</td></tr>
<tr><td>X/Y/Z only</td><td><code>G01 Z10 F100/60</code></td><td><code>F</code> = speed along the path.</td></tr>
</table>
<p>If you change a move's <code>F</code>, recalculate its rod distance, or the rod speed changes with it.</p>
<div class="note"><b>To verify:</b> time the step-up in an air run. About 32 s for 7.5 mm at 14 mm/min means the rule is right. If it takes minutes, the controller counts P in the path, and the step-up <code>F</code> is the rod speed instead.</div>
</section>

<section id="variables">
<h2>Variables and loops</h2>
<ul>
<li><b>R1 = Z target</b> (tool height). Each layer adds the layer height.</li>
<li><b>R2 = P target</b> (rod pusher position). Each push subtracts the rod amount.</li>
</ul>
<p>Set a start value with <code>G36</code>, change it with <code>G37</code>, then use it in a move:</p>
<pre><code>N000 G36 O$R1$ D9          R1 = 9
N000 G37 O$R1$ D1          R1 = 9 + 1 = 10
N000 G01 Z$R1$ F2/60       move Z to 10</code></pre>
<p>Only use R1 and R2. Other names must first be declared in the machine's CODESYS project.</p>
<h3>Why G75 comes before every G37</h3>
<p>The controller reads several lines ahead of the motion, and <code>G36</code>/<code>G37</code> change the variable when the line is read. <code>G75</code> makes the reader wait until all earlier moves have finished. Keep a <code>G75</code> before each group of <code>G37</code> lines. It also brings the machine to a brief stop there.</p>
<h3>Loops</h3>
<pre><code>N000 G36 D3            counter = 3
...
N110 G75               jump target
(two layers: one out, one back)
N000 G75
N000 G37 D-1           counter = counter - 1
N000 G20 L110          if counter is not 0, go back to N110</code></pre>
<div class="formula">Total layers = 1 + 2 &times; D</div>
<p>D3 gives 7 layers. A single-layer program can leave <code>G36 D3</code> in; it has no effect without the <code>G20</code> jump.</p>
</section>

<section id="calculations">
<h2>Calculations</h2>
<p>Five numbers define a single-line run: line length, traverse speed, rod speed, traverse height and start fill. Everything else is calculated from them. Examples use a 50 mm line, 45 mm/min traverse, 14 mm/min rod, Z 10 traverse and a 7.5 mm fill. Use the <a href="#calc">calculator</a> to do these automatically.</p>
<h3>1. Rod per line (the traverse <code>G37 O$R2$ D-&hellip;</code>)</h3>
<div class="formula">Rod per line = rod speed &times; line length &divide; traverse speed</div>
<p>Example: 14 &times; 50 &divide; 45 = <b>15.56 mm</b> &rarr; <code>D-15.56</code>.</p>
<h3>2. Step-up feed (the <code>F</code> on the Z + P line)</h3>
<div class="formula">F<sub>step</sub> = rod speed &times; Z step &divide; fill amount</div>
<p>Example: 14 &times; 1 &divide; 7.5 = <b>1.87 mm/min</b> &rarr; <code>F1.87/60</code>.</p>
<h3>3. Start positions (the two <code>G36</code> lines)</h3>
<ul>
<li>Z start = traverse height &minus; Z step. Example: 10 &minus; 1 = 9 &rarr; <code>G36 O$R1$ D9</code>.</li>
<li>P start = &minus;Z start. Example: <code>G36 O$R2$ D-9</code>.</li>
</ul>
<h3>4. Times</h3>
<ul>
<li>Fill time = fill &divide; rod speed. Example: 7.5 &divide; 14 = <b>32 s</b>.</li>
<li>Extra push time = extra rod &divide; rod speed. Example: 2 &divide; 14 = <b>8.6 s</b>.</li>
<li>Traverse time = line length &divide; traverse speed. Example: 50 &divide; 45 = <b>67 s</b>.</li>
<li>Approach time = distance &divide; approach speed. Example: P &minus;7 to &minus;9 at 3 mm/min = <b>40 s</b>.</li>
</ul>
<h3>5. Final P position and rod used</h3>
<div class="formula">P<sub>end</sub> = P<sub>start</sub> &minus; fill &minus; extra push &minus; rod per line</div>
<p>Example: &minus;9 &minus; 7.5 &minus; 0 &minus; 15.56 = <b>&minus;32.06</b>. Rod pushed after contact = 32.06 &minus; 9 = <b>23.06 mm</b>. Add the approach gap and check the rod has that much left.</p>
<h3>6. Track size (material balance)</h3>
<div class="formula">rod area &times; rod speed = track width &times; layer height &times; traverse speed</div>
<p>At 14 mm/min rod and 45 mm/min traverse, width &times; height = 0.311 &times; rod area. A taller gap needs more rod for the same width.</p>
<h3>Quick reference at 45 mm/min traverse, 1 mm step, 7.5 mm fill</h3>
<table>
<tr><th>Rod speed (mm/min)</th><th>Rod per 50 mm line</th><th>Rod per 69.5 mm line</th><th>Rod per 126 mm line</th><th>Step-up F</th><th>Fill time</th></tr>
{quick_table()}
</table>
</section>

<section id="anatomy">
<h2>Program anatomy</h2>
<p>Every program runs the same eight stages in order. Values are for the worked example, started at Z 9 and P &minus;7.</p>
<table>
<tr><th>#</th><th>Stage</th><th>Lines</th><th>What moves</th><th>Ends at</th><th>Time</th></tr>
<tr><td>1</td><td>Setup</td><td><code>LPA{{}}</code>, <code>G36</code> &times;3, <code>G90</code></td><td>Nothing. Sets R1 = 9, R2 = &minus;9, absolute mode.</td><td>&mdash;</td><td>&mdash;</td></tr>
<tr><td>2</td><td>Spindle start</td><td><code>M4 K800</code>, <code>G04 T6</code></td><td>Spindle on, wait for speed</td><td>&mdash;</td><td>6 s</td></tr>
<tr><td>3</td><td>Move to start</td><td><code>G01 X0 Y0.5</code>, <code>G01 X0 Y0</code></td><td>X/Y only; Z and P stay put</td><td>X0 Y0</td><td>short</td></tr>
<tr><td>4</td><td>Approach</td><td><code>G01 Z$R1$ F3/60</code>, <code>G01 P$R2$ FP3/60</code>, <code>FP0</code></td><td>Z to its start, then rod down to contact</td><td>Z 9, P &minus;9</td><td>40 s</td></tr>
<tr><td>5</td><td>Step-up and fill</td><td><code>G75</code>, <code>G37</code> &times;2, <code>G01 Z$R1$ P$R2$</code></td><td>Z up 1 mm while 7.5 mm of rod fills the gap</td><td>Z 10, P &minus;16.5</td><td>32 s</td></tr>
<tr><td>6</td><td>Extra push (optional)</td><td><code>G75</code>, <code>G37</code>, <code>G01 P$R2$ FP14/60</code>, <code>FP0</code></td><td>Rod only, tool still</td><td>P &minus;18.5</td><td>8.6 s</td></tr>
<tr><td>7</td><td>Traverse</td><td><code>G75</code>, <code>G37</code>, <code>G01 X0 Y50 P$R2$</code></td><td>Y and rod together: the deposit</td><td>Y 50, P &minus;34.06</td><td>67 s</td></tr>
<tr><td>8</td><td>Retract and end</td><td><code>G04 T3</code>, <code>G91</code>, <code>G01 Z10</code>, <code>G01 Z50</code>, <code>G04 T30</code>, <code>M5</code>, <code>G90</code>, <code>M30</code></td><td>Hold, lift Z 10 then 50 (incremental), wait, spindle off</td><td>Z 70</td><td>45 s</td></tr>
</table>
<ul>
<li>Stages 3&ndash;5 use absolute positions, so they end at the same place wherever the machine starts. Only the time changes.</li>
<li>Stage 8 is incremental (<code>G91</code>). End with <code>G90</code> so later manual moves are absolute.</li>
<li>P is never pulled back at the end.</li>
</ul>
</section>

<section id="templates">
<h2>Templates</h2>
<p>Replace each <code>&lt;NAME&gt;</code> with its value, or use the <a href="#calc">calculator</a> to fill them in.</p>
<table>
<tr><th>Placeholder</th><th>Meaning</th><th>Formula</th><th>Example</th></tr>
<tr><td><code>&lt;ZSTART&gt;</code></td><td>Z start</td><td>traverse height &minus; 1</td><td><code>9</code></td></tr>
<tr><td><code>&lt;PSTART&gt;</code></td><td>P start</td><td>&minus;ZSTART</td><td><code>-9</code></td></tr>
<tr><td><code>&lt;RPM&gt;</code></td><td>Spindle speed</td><td>chosen</td><td><code>800</code></td></tr>
<tr><td><code>&lt;FILL&gt;</code></td><td>Start fill rod</td><td>chosen</td><td><code>7.5</code></td></tr>
<tr><td><code>&lt;FSTEP&gt;</code></td><td>Step-up feed</td><td>rod speed &divide; FILL</td><td><code>1.87</code></td></tr>
<tr><td><code>&lt;EXTRA&gt;</code></td><td>Extra push before traverse</td><td>chosen</td><td><code>2</code></td></tr>
<tr><td><code>&lt;RODSPD&gt;</code></td><td>Rod speed</td><td>chosen</td><td><code>14</code></td></tr>
<tr><td><code>&lt;ROD&gt;</code></td><td>Rod per line</td><td>rod speed &times; LENGTH &divide; traverse speed</td><td><code>15.56</code></td></tr>
<tr><td><code>&lt;LENGTH&gt;</code></td><td>Line end in Y</td><td>chosen</td><td><code>50</code></td></tr>
<tr><td><code>&lt;TRAV&gt;</code></td><td>Traverse speed</td><td>chosen</td><td><code>45</code></td></tr>
</table>
<h3>Single line</h3>
<pre><code>{SINGLE_TEMPLATE}</code></pre>
<p>Without an extra push, delete the four lines from the second <code>G75</code> to the <code>FP0</code> after it.</p>
<h3>Multi-layer (back and forth)</h3>
<p>Total layers = 1 + 2 &times; <code>&lt;COUNT&gt;</code>. <code>&lt;FILL2&gt;</code> is the rod pushed at each later step-up (6.2 in the original program), and <code>&lt;FSTEP2&gt;</code> = rod speed &times; 1 &divide; FILL2.</p>
<pre><code>{MULTI_TEMPLATE}</code></pre>
<p>The <code>D1</code> in each <code>G37 O$R1$</code> line is the layer height. Change all three together and recalculate both step-up feeds.</p>
</section>

<section id="edits">
<h2>Common edits</h2>
<table>
<tr><th>To change</th><th>Edit</th><th>Also recalculate</th></tr>
<tr><td>Traverse height</td><td><code>G36 O$R1$ D&hellip;</code> to height &minus; 1</td><td><code>G36 O$R2$ D&hellip;</code> to minus the new Z start; your jog start position</td></tr>
<tr><td>Line length</td><td><code>Y&hellip;</code> on the traverse line</td><td>Rod per line</td></tr>
<tr><td>Traverse speed</td><td><code>F&hellip;/60</code> on the traverse line</td><td>Rod per line</td></tr>
<tr><td>Rod speed during traverse</td><td>Rod per line (<code>D-&hellip;</code>)</td><td>Nothing else</td></tr>
<tr><td>Rod speed during fill</td><td>Step-up <code>F&hellip;/60</code></td><td>Nothing else</td></tr>
<tr><td>Amount of start fill</td><td>Fill <code>D-&hellip;</code></td><td>Step-up <code>F</code>; P end and rod budget</td></tr>
<tr><td>Extra push before traverse</td><td><code>D-&hellip;</code> in the extra-push block</td><td>Keep <code>FP</code> equal to your rod speed; P end</td></tr>
<tr><td>Spindle speed</td><td><code>K&hellip;</code> on <code>M4</code></td><td>Nothing</td></tr>
<tr><td>Spin-up wait</td><td><code>T&hellip;</code> on the first <code>G04</code></td><td>Nothing</td></tr>
<tr><td>Approach speed</td><td><code>F3/60</code> / <code>FP3/60</code></td><td>Raise only for distance travelled in air</td></tr>
<tr><td>Number of layers</td><td><code>G36 D&hellip;</code> (layers = 1 + 2 &times; D)</td><td>Rod budget</td></tr>
<tr><td>Layer height</td><td>Every <code>G37 O$R1$ D1</code></td><td>Step-up feeds; rod per line</td></tr>
</table>
</section>

<section id="checklist">
<h2>Pre-run checklist</h2>
<ul class="check">
<li>Zeros set: Z 0 with the tool touching the plate; P 0 with the pusher on the rod and the rod on the plate.</li>
<li>P start in the program = minus the Z start.</li>
<li>Rod per line recalculated for the current length, traverse speed and rod speed.</li>
<li>Step-up <code>F</code> matches the intended fill rod speed.</li>
<li>Any extra push uses <code>FP</code> and is followed by <code>FP0</code>.</li>
<li>Enough rod left for the final P position plus the approach gap.</li>
<li>Program ends with <code>G90</code> before <code>M30</code>.</li>
<li>Comments removed (until confirmed to work).</li>
<li>Jogged Z up first, then P, then X0 Y0. Rod gap about 2 mm, checked with a feeler gauge.</li>
<li>Path clear of clamps at the start height.</li>
</ul>
<h3>Common mistakes</h3>
<table>
<tr><th>Mistake</th><th>What happens</th><th>Fix</th></tr>
<tr><td>Changing <code>F</code> on the traverse but not <code>D</code></td><td>Rod speed changes with it</td><td>Recalculate rod per line</td></tr>
<tr><td>Changing <code>Y</code> but not <code>D</code></td><td>Rod speed changes with the line length</td><td>Recalculate rod per line</td></tr>
<tr><td>Raising Z start but not P start</td><td>Rod pushes through air first; thin start</td><td>P start = &minus;Z start</td></tr>
<tr><td>Starting with the rod touching the plate</td><td>Rod dragged across the plate during the X/Y move</td><td>Start 1&ndash;2 mm above contact</td></tr>
<tr><td>Jogging P negative at Z 0</td><td>Rod pushed into the plate</td><td>Jog Z up first</td></tr>
<tr><td>Starting far above the start height</td><td>Approach at 3 mm/min takes minutes</td><td>Jog close first</td></tr>
<tr><td>A P-only move without <code>FP</code></td><td>P has no speed and may not move</td><td>Add <code>FP&hellip;/60</code>, then <code>FP0</code></td></tr>
<tr><td>Forgetting <code>G90</code> at the end</td><td>Later manual moves are incremental</td><td>Add <code>G90</code> before <code>M30</code></td></tr>
</table>
</section>

<section id="verify">
<h2>Still to verify on this machine</h2>
<ul class="check">
<li><b>Step-up speed rule.</b> Time a 7.5 mm step-up at <code>F1.87/60</code> in an air run. About 32 s confirms it; several minutes means the step-up <code>F</code> should be the rod speed instead.</li>
<li><b>What <code>LPA{{}}</code> does.</b> Find it in the machine's CODESYS project or the controller section of the manual.</li>
<li><b>Comments.</b> Load a short air-run program with one <code>( &hellip; )</code> comment and check it runs without an error.</li>
<li><b><code>M4</code> and <code>K</code>.</b> Confirm M4 is counter-clockwise and K is RPM.</li>
<li><b>Arc direction.</b> The manual lists G02 as counter-clockwise and G03 as clockwise, the reverse of the standard. Test at a safe height before programming any arc.</li>
</ul>
<h3>Sources</h3>
<ul>
<li><a href="https://content.helpme-codesys.com/en/CODESYS%20SoftMotion/_sm_cnc_din66025_change_variable_values.html">CODESYS: Changing variable values (G36, G37)</a></li>
<li><a href="https://content.helpme-codesys.com/en/CODESYS%20SoftMotion/_sm_cnc_din66025_time_synchronisation_with_interpolator.html">CODESYS: Timing synchronization with interpolator (G75)</a></li>
<li><a href="https://content.helpme-codesys.com/ja/CODESYS%20SoftMotion/_sm_cnc_din66025_jump.html">CODESYS: Jump (G20)</a></li>
<li><a href="https://content.helpme-codesys.com/en/CODESYS%20SoftMotion/_sm_cnc_din66025_usage_of_variables.html">CODESYS: Using variables</a></li>
<li><a href="https://product-help.schneider-electric.com/Machine+Expert/V2.0/fr/codesys_softmotion/codesys_softmotion/modules/_sm_cnc_din66025_basics.html">CODESYS: DIN 66025 fundamentals</a></li>
</ul>
</section>

<section id="calc">
<h2>Calculator and program generator</h2>
<p>Enter your settings. The numbers and the single-line program update as you type. Copy the program or download it as a <code>.cnc</code> file.</p>
<div class="calcgrid">
<div><label>Line length in Y (mm)</label><input id="len" type="number" step="any" value="50"></div>
<div><label>Traverse speed (mm/min)</label><input id="trav" type="number" step="any" value="45"></div>
<div><label>Rod speed (mm/min)</label><input id="rod" type="number" step="any" value="14"></div>
<div><label>Traverse height Z (mm above plate)</label><input id="zh" type="number" step="any" value="10"></div>
<div><label>Start fill rod (mm)</label><input id="fill" type="number" step="any" value="7.5"></div>
<div><label>Extra push before traverse (mm, 0 = none)</label><input id="extra" type="number" step="any" value="0"></div>
<div><label>Spindle speed (RPM)</label><input id="rpm" type="number" step="any" value="800"></div>
<div><label>Approach gap under rod at start (mm)</label><input id="gap" type="number" step="any" value="2"></div>
</div>
<div class="results" id="results"></div>
<p>
<button onclick="copyProg()">Copy program</button>
<button class="secondary" onclick="downloadProg()">Download .cnc</button>
<span id="copied" style="margin-left:10px;color:var(--muted)"></span>
</p>
<pre><code id="prog"></code></pre>
</section>
"""

JS = r"""
function v(id){ return parseFloat(document.getElementById(id).value); }
function f2(x){ return (Math.round(x*100)/100).toFixed(2).replace(/\.00$/,'').replace(/(\.\d)0$/,'$1'); }
function build(){
  const len=v('len'), trav=v('trav'), rod=v('rod'), zh=v('zh'), fill=v('fill'),
        extra=v('extra'), rpm=v('rpm'), gap=v('gap');
  const res=document.getElementById('results'), prog=document.getElementById('prog');
  if([len,trav,rod,zh,fill,extra,rpm,gap].some(isNaN) || trav<=0 || rod<=0 || fill<=0){
    res.innerHTML='<div><b>Check inputs</b><span>Traverse speed, rod speed and fill must be greater than 0.</span></div>';
    prog.textContent=''; return;
  }
  const zstart=zh-1, pstart=-zstart;
  const rodLine=rod*len/trav, fstep=rod/fill;
  const pend=pstart-fill-extra-rodLine;
  const rodUsed=-pend-zstart;
  const tFill=fill/rod*60, tExtra=extra/rod*60, tTrav=len/trav*60, tApp=gap/3*60;
  const jogP=pstart+gap;
  const cards=[
    ['Z start (G36 O$R1$)', f2(zstart)],
    ['P start (G36 O$R2$)', f2(pstart)],
    ['Jog to before start', 'Z '+f2(zstart)+', P '+f2(jogP)],
    ['Rod per line (D-)', f2(rodLine)+' mm'],
    ['Step-up feed (F/60)', f2(fstep)+' mm/min'],
    ['Final P position', f2(pend)],
    ['Rod used after contact', f2(rodUsed)+' mm (+'+f2(gap)+' approach)'],
    ['Approach time', Math.round(tApp)+' s'],
    ['Fill time', Math.round(tFill)+' s'],
    ['Extra push time', Math.round(tExtra)+' s'],
    ['Traverse time', Math.round(tTrav)+' s'],
    ['Total run (approx.)', Math.round((6+tApp+tFill+tExtra+tTrav+3+6+6+30)/6)/10+' min'],
  ];
  res.innerHTML=cards.map(c=>'<div><span>'+c[0]+'</span><b>'+c[1]+'</b></div>').join('');
  if(zstart<0){ res.innerHTML+='<div style="border-color:#e0a000"><b>Warning</b><span>Traverse height below 1 mm puts the Z start below 0 (a plunge).</span></div>'; }
  let L=[
    'N000 LPA{}',
    'N000 G36 O$R1$ D'+f2(zstart),
    'N000 G36 O$R2$ D'+f2(pstart),
    'N000 G36 D3',
    'N000 G90',
    'N000 M4 K'+f2(rpm),
    'N000 G04 T6',
    'N000 G01 X0 Y0.5 F500/60',
    'N000 G01 X0 Y0 F500/60',
    '',
    'N000 G01 Z$R1$ F3/60',
    'N000 G01 P$R2$ FP3/60',
    'N000 FP0',
    '',
    'N000 G75',
    'N000 G37 O$R1$ D1',
    'N000 G37 O$R2$ D-'+f2(fill),
    'N000 G01 Z$R1$ P$R2$ F'+f2(fstep)+'/60',
  ];
  if(extra>0){
    L=L.concat(['','N000 G75','N000 G37 O$R2$ D-'+f2(extra),'N000 G01 P$R2$ FP'+f2(rod)+'/60','N000 FP0']);
  }
  L=L.concat([
    '',
    'N000 G75',
    'N000 G37 O$R2$ D-'+f2(rodLine),
    'N000 G01 X0 Y'+f2(len)+' P$R2$ F'+f2(trav)+'/60',
    '',
    'N000 G04 T3',
    'N000 G91',
    'N000 G01 Z10 F100/60',
    'N000 G01 Z50 F500/60',
    'N000 G04 T30',
    'N000 M5',
    'N000 G90',
    'N000 M30'
  ]);
  prog.textContent=L.join('\n');
}
function copyProg(){
  const t=document.getElementById('prog').textContent;
  const done=()=>{document.getElementById('copied').textContent='Copied'; setTimeout(()=>document.getElementById('copied').textContent='',1500);};
  if(navigator.clipboard){ navigator.clipboard.writeText(t).then(done).catch(()=>fallback(t,done)); } else { fallback(t,done); }
}
function fallback(t,done){ const a=document.createElement('textarea'); a.value=t; document.body.appendChild(a); a.select(); try{document.execCommand('copy'); done();}catch(e){} a.remove(); }
function downloadProg(){
  const t=document.getElementById('prog').textContent+'\n';
  const name='AFSS_'+v('len')+'mm_rod'+v('rod')+'_trav'+v('trav')+'.cnc';
  const b=new Blob([t],{type:'text/plain'}); const a=document.createElement('a');
  a.href=URL.createObjectURL(b); a.download=name.replace(/[^A-Za-z0-9._-]/g,'_'); a.click(); URL.revokeObjectURL(a.href);
}
document.querySelectorAll('.calcgrid input').forEach(i=>i.addEventListener('input',build));
build();
"""


def page():
    nav_links = "\n".join(f'<a href="#{i}">{t}</a>' for i, t in NAV)
    return f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>FSAM CNC programming guide</title>
<style>{CSS}</style>
</head><body>
<nav><h1>FSAM CNC guide</h1>
{nav_links}
<a class="calc" href="#calc">Calculator &amp; generator</a>
</nav>
<main>{GUIDE}</main>
<script>{JS}</script>
</body></html>"""


HTML = page().encode("utf-8")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?")[0] in ("/", "/index.html"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(HTML)))
            self.end_headers()
            self.wfile.write(HTML)
        else:
            self.send_error(404)

    def log_message(self, fmt, *args):
        pass  # keep the console quiet


if __name__ == "__main__":
    # Bind to localhost only, so the page is not visible to other machines on the network.
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://localhost:{PORT}"
    print(f"FSAM CNC guide running at {url}  (Ctrl+C to stop)")
    try:
        webbrowser.open(url)
    except Exception:
        pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")