HOOK_TEXT = ""
_T = """In this town, cell phones barely work.
On PURPOSE.
My phone is basically a flashlight.
And this town is real.
It's Green Bank, West Virginia.
We live next to a GIANT telescope.
It's taller than the Statue of Liberty.
But it doesn't LOOK at space.
It listens.
And space whispers.
So the whole town has to keep it down.
Wi-Fi wasn't even allowed until 2025.
Then one night, the telescope heard something.
Buzz. Buzz. Buzz.
Everybody stared at the sky.
Aliens?
I put on my fancy shirt.
I made a sign.
I even made them a sandwich.
But there's a truck here that hunts for stray signals.
One time, it was flying squirrels.
Seriously.
Scientists had put trackers on them.
So the truck followed the buzz.
Past the school.
Past the cows.
Right down MY street.
It stopped at my house.
The aliens were in my YARD!
Something moved in the dark.
I held out the sandwich.
And it took a bite.
It was my dog.
His bed heater had a broken wire.
My DOG was jamming a giant telescope.
And a dog near here really did that once!
So we got him a new one.
And space was quiet again.
I had to tell Grandma.
So I called her.
No signal."""
SENTENCES=[[(w,{'2025.':'twenty twenty five.'}.get(w,w.lower())) for w in l.split(' ')] for l in _T.split('\n')]
GAPS={0:.3,1:.42,4:.36,7:.34,8:.42,9:.42,11:.5,12:.42,13:.42,14:.42,15:.5,18:.45,20:.4,21:.36,22:.45,24:.25,25:.25,26:.34,27:.42,28:.5,29:.5,30:.55,31:.6,32:.5,34:.4,35:.45,37:.45,38:.3,39:.55}
