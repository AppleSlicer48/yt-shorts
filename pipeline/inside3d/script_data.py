# "Why the claw always drops it" - 3D look-inside
# Sources: US6283475 (solenoid coil, shuttle drawn up closes jaws, grip depends on coil energy); Fun Zone crane manual (VR1 grab = highest voltage,
# VR2 carrying to chute = lowest, VR3 default 10%: every 10 plays stays high); Hackaday/bigclivedotcom; VICE; Vox via ABC7/BoingBoing.
_T = """Why does the claw always drop your prize right before the hole?
You'd think it's your aim.
But look inside the claw.
There's a coil of copper wire, around a metal rod.
Power turns that coil into a magnet.
The magnet yanks the rod up, and the fingers snap shut.
More power? Tighter grip.
Less power? Butterfingers.
And on many machines, the owner sets both.
Strong for the grab.
Weak for the ride home.
That's why it slips at the last second!
But every so often, it stays strong the whole way.
One machine's manual sets that to one in ten plays.
So who keeps turning it down?
The bear.
He likes it in there."""
SENTENCES=[[(w,w.lower()) for w in l.split(' ')] for l in _T.split('\n')]
GAPS={0:.3,1:.22,2:.45,3:.3,4:.28,5:.42,6:.3,7:.42,8:.3,9:.25,10:.3,11:.5,12:.35,13:.5,14:.55,15:.4}
