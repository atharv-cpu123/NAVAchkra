# Project context

The user is building a hackathon website called Navachakra. The stated submission deadline is 20 December. This is a sample demo, with the final product still to be developed.

The focus is household waste segregation in urban India. Sellers enter waste category and amount. Buyers have category, material, location and quantity preferences. Sellers see eligible buyers, buyers receive matching requests, and both sides can express interest, contact one another, negotiate and renegotiate terms.

There are six waste categories:
- Wet / biodegradable
- Dry recyclable
- Sanitary
- Domestic hazardous
- E-waste
- Construction and demolition

Sale, free collection and paid disposal are transaction modes. Restricted collection is a separate eligibility condition for designated collectors.

Requests automatically relist once and then expire. The current category-specific time periods are demo assumptions, not safe-storage guidance.

Two or more sellers may pool compatible waste to meet buyer minimum quantities and negotiate a shared deal. Each household approves terms. Contributions are tracked separately and changing a pool clears previous offers.

The prototype uses Bengaluru sample neighbourhoods and lets the user switch simulated seller/buyer accounts. Demo controls allow time advancement. Includes messages, counteroffers, scheduling, completion, history and notifications.

Implementation
- Single HTML/CSS/JavaScript template
- Embedded Plus Jakarta Sans font and Lucide icons
- localStorage key rlDemo3
- Inline SVG illustrations
- Python standard library build and static server
- Buyer switch was fixed by renaming role() to switchRole() to avoid a DOM property collision.

Remaining work for a production product
- Real authentication and multi-user database
- Server-side authorization and matching
- Real messaging, notifications and scheduled expiry
- Collector verification and local waste-rule validation
- Deployment and data/privacy handling
- Payment integration only if later agreed

The former cloud preview required Codex authentication and was difficult for the user to access. The user wants future development and hosting on their own Windows laptop. This archive is self-contained. No cloud connection is necessary.
