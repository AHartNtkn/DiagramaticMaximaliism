# Design a figure with someone who recognizes a useful example

A bracket around two products might mean “I could get either of these” or “I can promise whichever one is requested.” A sketch showing one flexible token supports both readings. To discover which difference matters, show a setup with two possible stocks. In one stock the requested product can be made. In the other it cannot. Show the actual successful assignment and the failed choice, then ask whether the setup should still appear as an offer. A person's answer resolves one decision about their intended figure. The native calculation establishes what is possible in each stock.

## Try the two consequences

Download and open the [offer worksheet](offer-worksheet.html). Each setup has one or more possible stocks. You see which stock arrived before deciding what each token produces. Each token works once. For every card, choose **Keep** if this setup should offer the particular request for your purpose. **Leave undecided** preserves an unresolved question. A substitution figure appears after every card has a decision. The page keeps the answers in the open tab.

Try keeping every request with at least one successful outcome. Setups v and w then offer {R, B} and {R, B, G}, respectively, so w can substitute for v on every reviewed single product. Revisit the cards and keep a request only if every stock can satisfy it. The profiles become {R, B} and {B}, so v can substitute for w. Both decisions are supported by the native evidence. The finite review establishes which request belongs to which setup under the decisions actually entered.

A filled cell records a kept offer; setup names in one row have identical profiles. Coverage of one row's filled cells by another gives a substitution for the reviewed requests. The same relation can be drawn by joining identical profiles on a plate and adding directed arrows for immediate strict inclusion. A directed path then witnesses substitution. The contrasting cards and the final figures serve different purposes. [Profiles and inclusion arrows for the two readings](../../archive/docs/research/responses/incorporated/bundle-28d9e1b/Q194/figures/Q194-singleton-figures.png)

## Change the question or the source

Setups v and p both support either R or B when each is asked about separately. If the person demonstrates that R **and** B should be delivered together on one run, the displayed distinction must change. Setup v's one flexible token cannot do both; p has two separate tokens. To create fresh cards including simultaneous two-product requests, run from the repository root:

```sh
python3 tools/sketch_review/worksheet.py tools/sketch_review/tokens.json /tmp/joint-offers.html --max-items 2
```

Open the generated worksheet in a browser. It includes all nonempty requests up to the stated bound; repeated products consume different tokens. With the supplied three products there are nine such requests and five setups, giving 45 local decisions. Asking about larger requests can substantially increase the work. A response to one revealing card supplies evidence for that card alone. For a different source, provide product names, token types with the products they may produce, and a nonempty list of possible token stocks per setup, following the [example input](../../tools/sketch_review/tokens.json). The worksheet implements the stated observed-stock, one-use-token rules. [Generator](../../tools/sketch_review/worksheet.py) · [Joint-demand figures](../../archive/docs/research/responses/incorporated/bundle-28d9e1b/Q194/figures/Q194-demand-figures.png)

On a different finite subject a designer can look for an attainable contrast by following actual native continuations, varying a possible consequence to an assured one, and finding where the two disagree. If somebody means a different kind of consequence, obtain a native demonstration and revise the probe scope. If all accessible cases satisfy both readings, ask for access to a case on which they diverge, or preserve the alternatives. The method assumes reliable local judgments on concrete accessible examples. The worked cases test the mathematical design procedure with constructed response policies. A claim about which prompts real people understand or what they prefer needs separate observations. [Construction, contracts and limits](../../archive/docs/research/responses/incorporated/bundle-28d9e1b/Q194/Q194-resolution.md)
