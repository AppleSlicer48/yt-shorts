HOOK_TEXT = ""
_T = """In this town, about half the people live underground.
My bedroom is a cave.
There's even a church down here.
And this town is real.
It's Coober Pedy, Australia.
In summer, it can hit 113 degrees.
But down here, it's about 75 all year.
So everybody sleeps great.
Except me.
My little sister SNORES.
And caves echo.
I begged Dad for my own room.
He handed me a pickaxe.
Because here, if you need a new room, you dig it.
So I dug.
Then I took a golf break.
Our golf course has no grass.
So you carry your own little square.
And it's so hot, people play at night.
With glowing balls.
Mine rolled down a pipe.
That pipe was somebody's air vent.
Clonk.
Somebody yelled, OW!
So I went back to digging.
On day three, I hit something shiny.
It was an opal!
People here really do find them while digging new rooms.
I was RICH!
I pulled it out.
And the whole wall fell down.
Then I heard a noise.
A monster?
Nope.
It was my sister.
I dug in a CIRCLE.
And guess who had my golf ball?
Dad loved it.
Now we share one GIANT room.
And you know what giant rooms do?
They echo."""
SENTENCES=[[(w,{'113':'one hundred thirteen','75':'seventy five'}.get(w,w.lower())) for w in l.split(' ')] for l in _T.split('\n')]
GAPS={0:.32,4:.36,7:.42,8:.4,9:.5,12:.42,13:.36,14:.45,19:.38,20:.3,21:.4,22:.5,23:.45,28:.35,29:.4,30:.5,31:.5,32:.5,33:.42,34:.5,35:.5,36:.5,37:.34,39:.62}
