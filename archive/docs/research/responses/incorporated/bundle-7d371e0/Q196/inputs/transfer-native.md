# Two specifications for a request-admission controller

This is an exact mathematical design case. The specifications and the commissioning record below are stipulated inputs, not measurements performed during this work.

## Intended use

A controller receives requests from four clients: Birch, Maple, Pine, and Willow. Its owner has specifications from two teams and wants to know what an approval justified by either specification permits the controller to promise using the other. Requests can name several clients. Every requested client must receive the service promised by the relevant native specification; averaging successful and unsuccessful clients is not acceptable. The owner also needs to know whether any missing installation information matters to those promises.

No particular request, common diagram, or rule for comparing the specifications has been chosen.

## Staffing team's native account

There are two workers, Rowan and Sable. Each worker can complete one unit job during the specified service window or remain idle. Every worker is eligible to complete the unit job of any of the four clients. A client job is assigned to at most one worker.

A native staffing configuration is a function from the two worker names to the five labels `idle`, `Birch`, `Maple`, `Pine`, and `Willow`, subject to the condition that two non-idle workers never receive the same client label.

The service promised to a requested client is completion of that client's unit job during this window. The staffing team may choose an admissible assignment after receiving the requested client names. It cannot use another service window or divide a job into fractional completion.

Access grants the eligibility lists, exhaustive generation of admissible worker assignments, and exact inspection of which client, if any, each worker serves. There is no probability law on assignments.

## Telemetry team's native account

There are four binary message channels named copper, silver, gold, and iron. For a campaign, the receiver knows which channels are active. Every inactive channel has known value zero. Each active channel holds an arbitrary unknown bit. The account specifies two received bits:

\[
\begin{aligned}
L &= x_{\mathrm{copper}}+x_{\mathrm{gold}}+x_{\mathrm{iron}},\\
R &= x_{\mathrm{silver}}+x_{\mathrm{gold}}.
\end{aligned}
\]

All additions are in \(\mathbb F_2\). The receiver obtains only the pair \((L,R)\), the active-channel list, and this specification. It receives no further equations or side information about active message values.

A native telemetry configuration assigns each channel one of the three labels `inactive`, `active with bit 0`, and `active with bit 1`. Its received pair is evaluated by the displayed equations, treating inactive values as zero.

The service promised to an active channel is exact recovery of its bit. For a campaign to justify the promised service, the receiver must be able to recover every active bit for every possible choice of the active message values. There is no probability law on those values and no permission to report an average or merely probable recovery.

Access grants exhaustive generation of native telemetry configurations and exact evaluation of the two receiver equations. Configurations need no time order.

## Available installation evidence

The four client names refer to the same four request roles in the controller's two installation records. Each client uses exactly one telemetry channel, and different clients use different channels. The channel-name entries in the installation record have been lost.

One authenticated commissioning observation remains: Birch was the only active client, its message was the known bit one, and the receiver reported \((L,R)=(1,1)\). No other commissioning observation is supplied. This observation should be interpreted using the telemetry specification; it does not directly name a channel.

If needed, a commissioning operator can repeat the same kind of test for any named client: make only that client active with known bit one and record \((L,R)\). A future test result is not already available. The operator cannot read the missing channel-name entries or inspect hidden message values through another interface.

## Native files and evaluation access

`transfer-native.json` gives the two specifications and commissioning record in independent native fields. `transfer_native.py` evaluates them without constructing a common feature table or making a comparative judgment.

```sh
python3 inputs/transfer_native.py staffing
python3 inputs/transfer_native.py telemetry
python3 inputs/transfer_native.py counts
```

The first command lists worker assignments. The second lists the ternary channel assignments and received pairs. The third reports only native enumeration sizes and syntax checks. Reading a staffing configuration requires inspecting its two worker labels. Evaluating a telemetry configuration uses the two specified binary equations. Any further construction or inference is work for the applying designer.
