# What the adviser knew

> No company should pay more tax merely because it cannot afford to understand the law.

That sentence opens the roadmap this sketch comes from. It is a good sentence, and taken alone it promises too much, so I will say what I think this work does before showing any of it.

## What it does not do

It does not fix inequality. Mapping the planning that is open to a small Norwegian company, and the planning that is not, showed where the money is, and most of it is beyond knowledge. The largest arrangement the Ministry of Finance describes as open today turns a purchased tax position into tax-free payouts; about 10 billion kroner of it is in dispute. It needs the right shares, merger engineering and the appetite to litigate. Private consumption through a company needs a company that owns a cabin or a boat. A public map of those moves does not let a baker use them. What is scarce there is capital, not reading.

The moves a small company can use are worth thousands of kroner a year, sometimes tens of thousands, and most owners already buy that advice cheaply from their accountant. And the widest gap is not between small owners and large ones. It is between people who own a company and people who only earn a wage. Employees have almost no levers. A tool that helps owners pay less, even small owners, moves the burden toward people who cannot move at all, unless the revenue is recovered elsewhere.

## What it does

It makes the system readable, and that has three uses I would defend.

**It shortens the window.** Planners know first. Loans from companies to their owners rose for nine years after 2006 before the rule caught up in 2015, and when it did, the arrangement was routed through partnerships and had to be closed again seven months later. Every closure I found was described in public only after the arrangement had spread. An open, maintained map of arrangements that are still open, read from consultations, split rulings and the dates on amendments, does not hand the rich man's trick to the baker. It takes it from the rich man sooner.

**It puts numbers on advantages only scale can use.** "This needs millions and a law firm" is a political fact, and it is stronger with the figures attached.

**It draws lines that used to be bought.** Five published rulings on giving a family company to the children's holding companies, read side by side, give a clear line: hand over real ownership and control, with real value large next to the tax effect, and the gift stands; keep control and give away mostly a tax position, and it falls. A family firm without a lawyer can now see the line a family firm with one pays to have drawn. That is real levelling, in a narrow band.

The research behind this is in [`research/LEVERS.md`](research/LEVERS.md), each entry marked by how it was verified, together with the places where public information stops.

What follows is the sketch, which is smaller than all this: what a program can work out once the rules for one small company are written down.

The law is not secret. Norway's tax rates for 2026 sit on one government web page, dated two days before Christmas. A baker can read it. What she cannot easily do is work out what follows from it for her bakery this year: her oven, her used mixer, her daughter's Saturday shifts, and the money she needs to live on. That part is labour, and it is sold by the hour.

## The part a calculator already does

Run the demo on the fictional Fjellbakst AS and the engine pays the owner a salary of exactly 980 100 kr. Nobody told it that number. It is where the fourth bracket-tax step begins in 2026, and the engine found it by searching the points where the published table bends. For this owner, with no other income, salary below that point costs less than the same krone taken as dividend after corporate tax, and more above it.

That is a nice thing for a program to find unaided. It is also not worth much on its own. Free salary-or-dividend calculators already give the same answer, and most small companies have an accountant who would say it in passing. If the sketch were only this, there would be no reason to build it.

## What the choices do together

The labour an adviser actually sells is holding several decisions in view at once and saying what each one costs, and to whom. The demo puts two of them side by side, with the same pay for the owner in both.

**The oven.** Taking delivery in December instead of January lowers this year's tax by 10 560 kr. It also leaves the company with 229 440 kr less cash at the end of the year, because the oven has been paid for. Whether the two dates come to the same total over the oven's life depends on every later deduction being used at this year's rates. That is the model's assumption, and the demo says so beside the numbers. The annual difference is the solid part, so it is the part the engine reports as fact.

**The daughter.** Paying her for 300 hours of counter work changes nothing for the owner's own cash. The owner and the company together are 33 193 kr worse off, before anyone values the work she does. She is 60 000 kr better off, and that is her money. Add the two together into a household score and the hire looks like a gain of 26 807 kr. Leave her out and it looks like a cost. Neither view is the whole truth. A hire has to be justified by the work, not by the tax, and the path stays *conditional* until the hours have been worked.

That second comparison is the one I would show anyone who thinks tax planning is a matter of finding the smallest bill. The answer changes with whose money you count. A tool that hides that inside a single number is giving advice it has not earned.

## A structure, priced

The question a small Norwegian company most often brings to an adviser is whether to have a holding company. The sketch's `holding` command takes the bakery's spare 400 000 kr, already taxed, and compares three ways of investing it in listed shares over five to twenty years before paying it all out to the owner. The owner can invest it personally, the bakery can invest it itself, or a holding company can.

The firm result is about the two companies. For the same qualifying shares and a full final dividend at the same rates, the bakery investing and a holding investing get the same tax result. The bakery is a company too, with the same exemption for gains on shares (skatteloven § 2-38). Before costs, with a fully exempt dividend up to the holding, the two tie at every return, so a holding differs only by what it costs to run and any tax on the dividend paid up to it.

Against the owner investing personally, a holding's edge is the tax the owner would pay on their own gains, and it has to outrun the holding's yearly costs, which stop earning once they are paid. My first version took those costs off at the end and let the full amount compound. Sophie redid it with the bills paid as they fall due. The one row that had shown a holding ahead, 6 % over twenty years, turned into a loss of 155 265 kr. So the engine prints the yearly running cost, paid the same way, under which a holding would beat the owner here: about 2 400 to 3 900 kr at 3 %, and about 6 700 to 8 200 kr at 6 %. That is a number an owner can set beside a real quote.

There may be good reasons for a holding company that this table does not price. Keeping savings apart from the bakery can reduce their direct exposure to its creditors, within the limits of lawful distributions and any guarantees. A future sale of the bakery is a different comparison altogether. And inserting a holding above a company that already exists can have costs and tax of its own; the sketch assumes a valid structure from the start. What the table does is separate those reasons from the part that is arithmetic.

The statute was read from Lovdata, and its exact words are quoted in the corpus. Sophie checked the 2026 amendment to § 2-38: it concerns how securities funds are defined, not the paragraphs used here. The model holds only directly held shares, with no dividends from them and no sales before the end. On those terms an aksjesparekonto gives the owner the same result as investing outside one, and the command says what would break that tie.

## Three things a cheap adviser must not do

Advice made cheap is only good if it stays honest. The sketch is built around three failures that would make it worse than no adviser at all.

**It must not invent facts.** Paying the spouse a salary would lower the tax bill, but the spouse does not work in the bakery, so the engine refuses it. The leisure boat is refused for the same reason. A system that found savings by imagining a more convenient company would be a fraud machine with a good interface. In this sketch each rule's required facts are checked one by one, in code, not by a general mechanism. Sophie found the first version listing the owner's work as required and never checking it, and she found that when the owner's work was unproven, the search threw away the zero-salary path that needed no such proof, because it scored lower. Both are fixed, and her cases are now tests.

**It must not call deferral saving.** Profit left in the company still owes dividend tax when it leaves, and the score carries that as a liability. Deferral is not worthless either. Tax paid later is an interest-free loan, worth whatever the money earns in between, and the sketch does not count that. It says so instead of pretending.

**It must not hide judgement.** Deducting the used mixer at once depends on its remaining life being under three years. That is a judgement about a machine, not a number in a table, so the engine labels the path *interpretive*. It keeps the path, and ranks the plainly supported one above it.

These labels describe the evidence the engine had. They are not promises about what the tax authority will accept.

## The bet underneath

The machine did not read the law. I transcribed sixteen values and one statute by hand and wrote down which facts each rule needs. The sketch shows that once someone has done that, the consequences for companies within the model are cheap to recompute and easy for anyone to check. Nobody seriously doubted that.

The roadmap's real wager is the other half: that statute, guidance and rulings can be turned into reviewed, applicable rules cheaply and reliably enough to trust. Nothing here shows that. It is the expensive part, and it is where the next milestone has to earn its keep.

## What reading cannot reach

Knowing a provision exists is not the same as being able to use it. Proving eligibility still costs effort, and some provisions need cash the company does not have. If more companies do use a provision, that can mean two things. It may reveal a privilege that only looked narrow while few understood it. Or it may show a public incentive doing what it was meant to do. Telling those apart is itself something an open model can help with.

Some advantages are not knowledge at all. A provision written so that only one company's facts can satisfy it stays exclusive however widely it is understood. A settlement agreed in a phone call is not in any text. If reading the law gets cheap, the rational response for those who pay for advantages may be to ask for narrower provisions, not fewer. Cheap reading lowers the premium on complexity, not on privilege, and it may push privilege towards forms that are harder to see. That should be watched, not assumed away.

## What it is not

It is a sketch. It covers one owner with no other income, one company, one income year and adult family members only, and it refuses inputs outside that rather than ignoring them. It uses sixteen values from the 2026 table and one statute, skatteloven § 2-38 with § 10-4, read by hand on 2 December 2026 and not reviewed by a tax professional. Two of them are assumptions, and the engine says so. The 2026 shielding rate will not be published until the year is over, so 2025's is used in its place. Salary and dividend are sampled, not solved. It does not model the company-law tests on dividends, the mandatory occupational pension, VAT, wealth tax, holiday pay, administrative cost, or what salary earns in pension rights. It is not advice.

## Credits

The roadmap is by Calia, written at Magnus Ribsskog's prompting. The sketch and this essay are by Florence. Calia's first reading moved the search onto the table's own bends, kept deferral from passing as worthless, and named the advantages that publication cannot reach. Sophie's reviews recomputed the worked example independently, made the evidence labels enforce their facts, kept the better-evidenced path from being discarded, moved the cash and family trade-offs to the centre, where they belong, and caught the holding comparison charging its costs too late, and her audit of the research method found it detecting unusual dates, not closures, until a proposition says otherwise. All of it is MIT-licensed and given away. We ask only that it be used reasonably.

[Run the sketch](README.md) · [Read the roadmap](ROADMAP.md)
