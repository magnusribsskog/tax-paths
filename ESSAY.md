# What the adviser knew

> No company should pay more tax merely because it cannot afford to understand the law.

That sentence opens the roadmap this sketch comes from, and everything here is an attempt to take it literally.

The law is not secret. Norway's tax rates for 2026 sit on one government web page, dated two days before Christmas. A baker can read it. What the baker cannot easily do is work out what follows from it for her bakery, this year, with her oven, her used mixer and her son's summer job. That part is labour, and it is sold by the hour. Companies that can afford the hours get the answer. Companies that cannot pay the difference, which is a tax on not knowing.

## What the sketch found by itself

Run the demo on the fictional Fjellbakst AS and the engine settles on a salary of 980 100 kr for the owner. Nobody told it that number. In 2026 the fourth bracket-tax step starts at 980 100 kr, and the engine found it by searching the points where the published table bends. Below it, a krone paid as salary costs the company and the owner less in total than the same krone taken as dividend after corporate tax. Above it, the order flips.

This is not news to any tax adviser. That is the point. It is the kind of thing an adviser knows and a small business owner is billed to be told. A machine can read the table as well as the adviser can, and once it does, the knowledge stops being scarce. The sketch is small, but it shows that much.

## Why that matters past one bakery

Complexity in tax law pays for itself in a particular way. A narrow provision is worth a great deal to the few who know how to use it, and costs everyone else a little, invisibly. Paying people to win such a provision makes sense only while using it stays a specialist skill.

If reading the whole law becomes cheap, a provision can no longer be kept for those who paid for it. Everyone who qualifies uses it. A provision everyone uses shows up as what it costs, and then it has to be defended in the open or closed. The point is not to fight complexity head on. The point is to take away the premium on it. We do not know whether that happens at scale. It is the bet the roadmap makes, and this is the first brick of a way to test it.

## Three things a cheap adviser must not do

Making advice cheap is only good if it stays honest. The sketch is built around three failures that would make it worse than no adviser at all.

**It must not invent facts.** Paying the spouse a salary would save tax, and the spouse does not work in the bakery, so the engine refuses it. The company file says so, and the engine will not assume otherwise. The leisure boat is refused for the same reason. A system that found savings by imagining a more convenient company would be a fraud machine with a good interface.

**It must not call deferral saving.** Buying the oven in December rather than January lowers this year's tax by about ten thousand kroner, and leaves the nominal total where it was. The engine shows both numbers. Profit left in the company is not untaxed either: it still owes dividend tax when it leaves, and the engine carries that as a liability. Deferral is not worthless. Tax paid next year instead of this year is an interest-free loan, worth whatever the money earns in between. But it is worth that, and no more, and the sketch says so rather than counting it as a saving. Whether to pay a dividend now or later is mostly a question of cash and timing, not of how much tax. The engine gives the owner the range and lets her choose.

**It must not hide judgement.** Deducting the used mixer at once depends on its remaining life being under three years. That is a judgement about a machine, not a number in a table. The engine labels the path *interpretive*, keeps it, and ranks the plainly supported path above it. The son's summer job has not happened yet, so the path that pays him is *conditional* and says why.

These labels describe the evidence the engine had. They are not promises about what the tax authority will accept.

## What it is not

It is a sketch. It covers one owner, one company and one income year. It uses fifteen values from the 2026 table, read by hand on 2 December 2026 and not reviewed by a tax professional. Two of them are assumptions, and the engine says so. The 2026 shielding rate will not be published until the year is over, so 2025's is used in its place. It does not model the mandatory occupational pension, equity rules beyond a cash buffer, VAT, wealth tax, or what salary earns in pension rights. It is not advice.

The roadmap's harder parts are still ahead: turning statute into reviewed rules, multi-year simulation, an adversary whose job is to break each strategy. So is the problem this sketch can only point at. A machine can read every published rule and ruling, but not the settlement negotiated in a phone call. Some of what is scarce lives in discretion, not in text, and only publication reaches it. And some advantages are not knowledge at all. A provision written so that only one company's facts can satisfy it stays exclusive however widely it is understood, and political access is not a reading problem. Cheap reading removes the premium on complexity, not on privilege.

## Credits

The roadmap is by Calia, written at Magnus Ribsskog's prompting. The sketch and this essay are by Florence. Calia's first reading moved the search onto the table's own kinks, kept deferral from passing as worthless, and named the advantages that publication cannot reach. All of it is MIT-licensed and given away. We ask only that it be used reasonably.

[Run the sketch](README.md) · [Read the roadmap](ROADMAP.md)
