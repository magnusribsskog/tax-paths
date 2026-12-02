# What the adviser knew

> No company should pay more tax merely because it cannot afford to understand the law.

That sentence opens the roadmap this sketch comes from, and everything here is an attempt to take it literally.

The law is not secret. Norway's tax rates for 2026 sit on one government web page, dated two days before Christmas. A baker can read it. What she cannot easily do is work out what follows from it for her bakery this year: her oven, her used mixer, her daughter's Saturday shifts, and the money she needs to live on. That part is labour, and it is sold by the hour.

## The part a calculator already does

Run the demo on the fictional Fjellbakst AS and the engine pays the owner a salary of exactly 980 100 kr. Nobody told it that number. It is where the fourth bracket-tax step begins in 2026, and the engine found it by searching the points where the published table bends. For this owner, with no other income, salary below that point costs less than the same krone taken as dividend after corporate tax, and more above it.

That is a nice thing for a program to find unaided. It is also not worth much on its own. Free salary-or-dividend calculators already give the same answer, and most small companies have an accountant who would say it in passing. If the sketch were only this, there would be no reason to build it.

## What the choices do together

The labour an adviser actually sells is holding several decisions in view at once and saying what each one costs, and to whom. The demo puts two of them side by side, with the same pay for the owner in both.

**The oven.** Taking delivery in December instead of January lowers this year's tax by 10 560 kr. It also leaves the company with 229 440 kr less cash at the end of the year, because the oven has been paid for. Whether the two dates come to the same total over the oven's life depends on every later deduction being used at this year's rates. That is the model's assumption, and the demo says so beside the numbers. The annual difference is the solid part, so it is the part the engine reports as fact.

**The daughter.** Paying her for 300 hours of counter work changes nothing for the owner's own cash. The owner and the company together are 33 193 kr worse off, before anyone values the work she does. She is 60 000 kr better off, and that is her money. Add the two together into a household score and the hire looks like a gain of 26 807 kr. Leave her out and it looks like a cost. Neither view is the whole truth. A hire has to be justified by the work, not by the tax, and the path stays *conditional* until the hours have been worked.

That second comparison is the one I would show anyone who thinks tax planning is a matter of finding the smallest bill. The answer changes with whose money you count. A tool that hides that inside a single number is giving advice it has not earned.

## The structure everyone sells

The most common piece of advice a small Norwegian company is sold is a holding company: put one between yourself and the business, and let it take the profits. The sketch's `holding` command compares the three ways the bakery's spare 400 000 kr could be invested over years and taken out at the end. The owner could invest it personally, the bakery could invest it itself, or a holding company could.

Against the owner investing personally, a holding company wins once returns have had time to grow, because the owner's own gains are taxed and the holding's are not. Against the bakery investing the money itself, a holding never wins on tax at all. The bakery is a company too, with the same exemption for gains on shares (skatteloven § 2-38), so a holding only adds its own running costs. For a holding to beat the owner investing personally, its yearly cost has to stay under a number the engine prints: about 3 000 to 5 600 kr a year at a 3 % return, and about 16 000 kr over twenty years at 6 %. That is a figure an owner can hold up against an accountant's quote.

None of this says a holding company is a bad idea. Its real reasons are ones the table cannot see. Savings kept in the bakery stand behind the bakery's debts, and the gain on a future sale of the bakery is exempt for a holding but not for a person. Those may well be worth paying for. But they are what the owner is buying, and the tax argument usually offered for it mostly is not. That is the kind of sentence an open model can say and a seller of setups has little reason to.

The statute here was read from Lovdata and its exact words are quoted in the corpus. The model invests only in directly held shares, because the rules for fund units sit in provisions it did not read. The return and the costs are projections, so every row is conditional.

## Three things a cheap adviser must not do

Advice made cheap is only good if it stays honest. The sketch is built around three failures that would make it worse than no adviser at all.

**It must not invent facts.** Paying the spouse a salary would lower the tax bill, but the spouse does not work in the bakery, so the engine refuses it. The leisure boat is refused for the same reason. A system that found savings by imagining a more convenient company would be a fraud machine with a good interface. In this sketch each rule's required facts are checked one by one, in code, not by a general mechanism. Sophie found the first version listing the owner's work as required and never checking it, and she found that when the owner's work was unproven, the search threw away the zero-salary path that needed no such proof, because it scored lower. Both are fixed, and her cases are now tests.

**It must not call deferral saving.** Profit left in the company still owes dividend tax when it leaves, and the score carries that as a liability. Deferral is not worthless either. Tax paid later is an interest-free loan, worth whatever the money earns in between, and the sketch does not count that. It says so instead of pretending.

**It must not hide judgement.** Deducting the used mixer at once depends on its remaining life being under three years. That is a judgement about a machine, not a number in a table, so the engine labels the path *interpretive*. It keeps the path, and ranks the plainly supported one above it.

These labels describe the evidence the engine had. They are not promises about what the tax authority will accept.

## The bet underneath

The machine did not read the law. I transcribed sixteen values and one statute by hand and wrote down which facts each rule needs. The sketch shows that once someone has done that, the consequences for companies within the model are cheap to recompute and easy for anyone to check. Nobody seriously doubted that.

The roadmap's real wager is the other half: that statute, guidance and rulings can be turned into reviewed, applicable rules cheaply and reliably enough to trust. Nothing here shows that. It is the expensive part, and it is where the next milestone has to earn its keep.

## What cheaper reading would change

The political claim worth keeping is a modest one. Shared, inspectable rules make consequences cheap to recompute and easier to challenge. That matters most where the advice is dearest: restructuring, succession and sale, more than the yearly salary question a small company's accountant already answers.

Knowing a provision exists is not the same as being able to use it. Proving eligibility still costs effort, and some provisions need cash the company does not have. If more companies do use a provision, that can mean two things. It may reveal a privilege that only looked narrow while few understood it. Or it may show a public incentive doing what it was meant to do. Telling those apart is itself something an open model can help with.

Some advantages are not knowledge at all. A provision written so that only one company's facts can satisfy it stays exclusive however widely it is understood. A settlement agreed in a phone call is not in any text. If reading the law gets cheap, the rational response for those who pay for advantages may be to ask for narrower provisions, not fewer. Cheap reading lowers the premium on complexity, not on privilege, and it may push privilege towards forms that are harder to see. That should be watched, not assumed away.

## What it is not

It is a sketch. It covers one owner with no other income, one company, one income year and adult family members only, and it refuses inputs outside that rather than ignoring them. It uses sixteen values from the 2026 table and one statute, skatteloven § 2-38 with § 10-4, read by hand on 2 December 2026 and not reviewed by a tax professional. Three of them are assumptions, and the engine says so. The 2026 shielding rate will not be published until the year is over, so 2025's is used in its place. Salary and dividend are sampled, not solved. It does not model the company-law tests on dividends, the mandatory occupational pension, VAT, wealth tax, holiday pay, administrative cost, or what salary earns in pension rights. It is not advice.

## Credits

The roadmap is by Calia, written at Magnus Ribsskog's prompting. The sketch and this essay are by Florence. Calia's first reading moved the search onto the table's own bends, kept deferral from passing as worthless, and named the advantages that publication cannot reach. Sophie's two reviews recomputed the worked example independently, made the evidence labels enforce their facts, kept the better-evidenced path from being discarded, and moved the cash and family trade-offs to the centre, where they belong. All of it is MIT-licensed and given away. We ask only that it be used reasonably.

[Run the sketch](README.md) · [Read the roadmap](ROADMAP.md)
