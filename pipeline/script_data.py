def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why is the bottom of a soda can a dome? (2026-12-08)
# Sources: CSM 2005 "Now you know" (citing Henry Petroski): flat bottom - "The pressure would push it out, and the can would rock";
#            "The concave bottom acts like an arch dam to resist the pressure".
#          CSM 2015 "The surprising science behind the aluminum soda can": dome withstands greater pressure than flat; CO2;
#            "up to 90 pounds per square inch (about six times regular atmospheric pressure)"; walls "less than a tenth of a millimeter thick";
#            about 100 billion cans a year.
#          Mashed (2023): handles higher pressures than a flat bottom; up to 90 psi; reduces metal needed; helps stacking.
#          Food Republic (2024): withstands more pressure than a flat bottom; aluminum about 75 microns thick; stacking.
#          99% Invisible: arched shape requires less material than a flat bottom, distributes loads like an architectural dome;
#            500 billion+ cans a year.
#          Hackaday (2015) comment by a can-company R&D engineer: flat bottom "will just bulge".
TITLE = "Why Soda Cans Have a Dome on the Bottom 🥤"
HOOK_TEXT = "WHY IS IT\nCURVED IN?"

def ws(text):
    return [W(x) for x in text.split()]

SENTENCES = [
    ws("Why is the bottom of every soda can curved in like this?"),
    ws("And no, it's not just so the cans can stack."),
    ws("Soda is full of carbon dioxide, and that gas pushes out hard."),
    [W("Inside"), W("a"), W("sealed"), W("can,"), W("that's"), W("up"), W("to"), W("90", "ninety"), W("pounds"), W("per"), W("square"), W("inch.")],
    ws("About six times the air pressure around you."),
    ws("And the walls are less than a tenth of a millimeter thick!"),
    ws("A flat bottom would bulge out, and the can would rock."),
    ws("To stay flat, the bottom would need way thicker metal."),
    ws("But a dome pushes back like an arch, spreading the force around the curve."),
    ws("So the can stays strong using less metal, across billions of cans a year."),
    ws("And that's why the bottom of every soda can is curved in like this."),
]
