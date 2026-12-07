def W(s, spoken=None):
    return (s, spoken if spoken is not None else s)

# Topic: Why did old cars have huge steering wheels? (2026-12-07)
# Sources: PistonHeads "PH Origins: Hydraulic power steering" (2018): heavier cars + wider tyres made steering hard;
#            makers fitted larger-diameter steering wheels; Davis/Jessup system by 1926; Chrysler Hydraguide on 1951 Imperials.
#          KBB "Top innovations of the 1950s": started in 1951 with Chrysler's Hydraguide hydraulic power steering.
#          Uni Wuppertal "When driving cars became easier" (2026): Davis invented it in 1926; Chrysler Imperial first car maker (1951).
#          Zwischengas "When steering wheel work was still strenuous" (2014): hardly any cars had power steering; 1951 series production.
#          tywkiwdbi (quoting ELI5): "the additional leverage from a larger steering wheel was important".
#          Audi magazine "Hands on": hydraulic power steering allowed wheels to become much smaller.
TITLE = "Why Old Cars Had Giant Steering Wheels 🚗"
HOOK_TEXT = "WHY WAS IT\nSO HUGE?"

def ws(text):
    return [W(x) for x in text.split()]

SENTENCES = [
    ws("Why did old cars have such giant steering wheels?"),
    ws("And no, it wasn't just for style."),
    ws("Old cars had no power steering, so turning the front tires took pure muscle."),
    ws("As cars got heavier, with wider tires, steering got even harder."),
    ws("So carmakers made the wheels bigger, because a bigger wheel works like a longer lever."),
    ws("Your hands move farther, but each turn takes way less force."),
    [W("An"), W("engineer"), W("named"), W("Francis"), W("Davis"), W("built"), W("power"), W("steering"), W("back"), W("in"), W("the"), W("1920s,", "nineteen twenties,")],
    [W("But"), W("it"), W("took"), W("until"), W("1951", "nineteen fifty-one"), W("to"), W("reach"), W("a"), W("car"), W("you"), W("could"), W("buy:"), W("the"), W("Chrysler"), W("Imperial.")],
    ws("Now a hydraulic pump did the heavy lifting, so wheels could finally shrink."),
    ws("And that's why old cars needed such giant steering wheels."),
]
