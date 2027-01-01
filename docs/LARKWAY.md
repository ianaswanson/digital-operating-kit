# Larkway: the settled facts

Every example and the journey use these facts. Check here before writing a date, a number or a name. If a page needs a different fact, change it here first and then on every page that uses it. Larkway and Alder Falls are fictional.

## The company
- A ride-hailing app in its second year: about 40 staff, three product teams, nineteen products. Brand color: teal.
- The project is Scheduled rides for business. A company books airport rides for its staff up to seven days ahead, at an upfront price, on one monthly invoice.
- Three small first wins shipped before it (C005): a business sign-up page, a sales report and a cleaned airport pickup dataset. It is not a first win itself.

## The cast
| Name | Role | Pronoun |
|---|---|---|
| Priya | Product lead. Owns scope and launch dates | she |
| Sam | Designer and user researcher (two roles, one person) | none used: write "Sam" |
| Omar | Tech lead. Payments code owner | he |
| Jess | Developer. Still on the team throughout | she |
| Wen | Data lead. Manages Leo | she |
| Leo | Data engineer. Still on the team throughout | he |
| Nadia | Head of Larkway for Business, the business owner. Decides pricing and cancellation rules | she |
| The CTO | Sponsor | none used |

By role only: platform lead, security reviewer, support lead, finance lead, legal counsel. Operations analysts review high prices. People who leave are never cast members: a contract developer who built invoicing (joins 3 February, leaves 31 March) and a second data engineer (last day 27 March).

## The calendar (2 March is a Monday)
| When | What |
|---|---|
| October | Vision: a company can get its staff to the airport without any chasing. First one-page product strategy: win on price. Changed in December, after interviews, to win on certainty. "Not now": charter buses, trips that do not touch an airport and, from January, group bookings (C234) |
| Late November | Work starts (week 1) |
| December | Storage and test decisions; accessibility standard added; legal counsel lists the accessibility laws and contracts that apply (C139) |
| 5 January | Group bookings left out of release 1 |
| 2 to 20 February | Penetration test, fixes and retest |
| January to late March | Email protection: watch only in January, quarantine by mid-February, reject in late March (C232). The invoices sent by hand come from the finance tool until they are automated |
| 16 February | Launch checklist opened |
| 26 February | Pilot opens with three companies |
| 2 March, 9am | Opens to all business customers. Email to 4,000 companies; peak of 1,100 users |
| 8 March | Clocks go forward |
| 1 April | First monthly invoices, on the 1st from then on. Sent by hand at first; automated about six weeks after launch |
| 2 April | A customer's accounts clerk reports that the PDF invoice cannot be read by a screen reader, a gap already in the accessibility statement. Spreadsheet sent the same day; fixed when invoices are automated in mid-April (C139). The customer whose contract names WCAG 2.1 AA was told before launch |
| End of March | First quarterly check of the AI use list finds chat summaries switched on in the support desk tool. Off the same day, back on in April with an owner: support lead (C172) |
| May | Redesigned booking form, behind a flag |
| September | Group bookings added to the next cycle |

## Targets and rules
- Reliability: 99.5 percent of booking requests succeed within two seconds, over 30 days.
- Outside check: every five minutes from five places.
- On-call for business bookings: weekdays, 3am to midnight. Weekends only by agreement, such as the pilot or a conference. The invoice portal: weekdays, 8am to 6pm.
- A release of business bookings on a Friday is checked again that evening, while someone is still on call (workshop page, C082).
- Severity: Sev 1 (booking down or data exposed), Sev 2 (a main task fails for some, or money at risk), Sev 3 (workaround), Sev 4 (cosmetic). Support priorities P1 to P4 line up with these.
- Support: one desk for riders, drivers and business customers. Business accounts get a first reply within four hours. First three weeks: 60 business tickets, 20 of them about the purchase order field, moved before 1 April (C088).
- Booking API image: scanned 13 April, base image flaw published 27 May, flagged and fixed 28 May; running images rebuilt weekly since. Python 3.11 upgrade planned for spring, ahead of October 2027 (C060).
- Accessibility testing: all automated checks pass 20 February; VoiceOver finds unnamed pins on the pickup map 23 February; the booking page passes every line 25 February, with VoiceOver and NVDA (C017).
- Load test: 1,500 expected in the launch hour, about 700 at once; staging made full size with a million made-up bookings; stalls at 300 on 10 February (slow query), holds 2,000 on 13 February with 99.7 percent of booking requests in two seconds; 2 to 20 copies, minimum 10 on launch morning; 1,100 at once on 2 March (C095).
- Staging: matches production since January, except size, names, secrets, made-up data, and test modes for payments and texts (texts go to a test inbox). 300 made-up bookings. Saved addresses fault caught there on 10 June, live 12 June (C056).
- Recovery: back within four hours, at most one hour of bookings lost.
- Success measures: booking completion above 80 percent, support chats about bookings down by a quarter, median booking time under three minutes. Take-up: 40 percent of bookings online by week eight.
- Cancellation: free up to 24 hours before pickup at launch, later two hours. After that, a fee.
- Drivers are assigned by the evening before.
- Prices: upfront fare; waiting is free for 10 minutes, then 50 cents a minute. A price estimate costs a few cents. Unusually high estimates go to a person. If the model fails, the fixed rate table is used.
- Safety line for riders in danger: staffed at all hours (C231).
- Retention: personal trip details one year, driver chat 90 days, invoices for the tax period (seven years in the journey).
- "Booked rides" are all bookings; "completed rides" (also "trips") had a rider on board. They differ by about a tenth.

## Added on 25 December (list decisions 20 to 58)
- Hosting: the booking product was confirmed in late November in the US region that already holds trip data; the list of where data sits was made in December and published before the pilot (C223). It runs in managed containers; its message queue is specific to that provider (C068).
- Database: managed PostgreSQL with a standby from December. Update hour Wednesdays, 3am to 4am. Failover practice in staging in January. A real switch on a Wednesday in June at 3:12am takes about a minute and pages nobody. Invoice PDFs in file storage from April (C235).
- Driver app: new version starts 11 February, paused at 5 percent on 13 February (crashes on older iPhones), fixed version 17 to 23 February. Old versions work for six months. Business rides go only to drivers whose app can show them (C237).
- Booking page speed: target 2.5 seconds for three of four phone visits. 5.2 seconds after launch, 2.3 by the end of April. In June the check stops a chat button at 3.9 seconds (C241).
- Email booking desk: about 600 emails a month. Practice move on 19 February, 11 of 160 rides fail. Sheet locked 1 March, 6pm; 148 rides moved. Upcoming rides are saved every hour in the old layout until 15 March, the last day to go back. The desk still enters emailed requests in the new product (C248), so the take-up target counts only bookings companies make themselves (C210).
- Lost day of booking changes: caused by a script run by hand, which the standby copied at once (C091).
- Invoicing: compared in mid-December for 200 companies over three years, at $40 an hour: the finance tool $72,000, a billing product $58,000 with hand fixes, own grouping code on the payment provider $57,000; the last is chosen, and the finance tool is the fallback (C240). On 9 March, 20 tasks are left after weeks of 3, 5, 2, 6 and 4: better than even by 10 April, nine in ten by 17 April. The contract developer gives notice on 17 March, and four tasks, including company logos on invoices, move later; the payment provider approves automatic invoices on 27 March; live on 15 April (C243).
- Second developer: in the May budget, 90 applicants, five finalists, accepts in June, starts in July (C244). First fix: a terminal missing from confirmation emails (C125).
- Portfolio review, October: nineteen products. Three grow, twelve stay, two receipt products merge, two stop. Sixteen by spring (C246).
- Coding agents: March spend up 30 percent; on the invoicing product it doubled while merges fell. Short specs and a second reviewer from April. By May, spend there is down a third; by the June invoices, disputed lines are down a fifth, helped by clearer terms (C023, C164).
- June: an address box change triples the maps cost per booked ride; alert on day 4, fixed on day 6 (C013). First savings review cuts the monthly cloud bill by 12 percent (C074).
- Release 2.3.0 set some pickups half an hour early; fixed in 2.5.1 (C063).
- Booking assistant, actions: only answers at launch. From September it acts: alone, it resends a receipt or moves a pickup by up to an hour if no driver is assigned. It asks the booker before any cancellation or a change to more than three rides. Refunds wait for a person in support. It never changes a payment card or closes an account. One Thursday it finds 14 Friday rides to cancel and asks; the booker picks two (C249).
- Booking assistant, memory: none at launch. Tested on made-up travelers in early October, live in late October with three facts only (home airport, language, how receipts are sent), deleted after a year without use. In November a traveler has their airport forgotten, and a copy is found in a summary (C250).
- Booking assistant sources: 40 pages with owners before launch, six old or repeated pages left out. The Wednesday after the two-hour cancellation rule goes live, it quotes the 24-hour rule from an unlisted PDF; removed the same day (C242).
- May: a report of the value of completed business rides is 9 percent above finance, because about one in eleven had a price change and was counted twice. Invoices were right (C245).
- Pickup address: typed, with the map as a second way, since December; "Which entrance?" is Larkway's own pattern (C029).
- Price feed: backup drill fails 4 February, runbook fixed 5 February, repeat takes 25 minutes on 6 February; real failure 22 April, fixed in half an hour (C133).
- Threat session for ride reports: 8 December, 10am, five issues (C104). Security review 23 February: two fixes, three accepted low risks, reviewed in June (C097).
- Business plan: upfront fare plus a $3 booking fee per ride, no fee for the first 30 days. A $48 fare shows as $51 from the first screen (C212, C247). Companies keep a card on file with the payment provider, charged monthly with the invoice (C213, C239).
- January design check removes a late fee, a false "2 cars left" line and phone-only account closing (C247). Only two uses need a question: news email and phone location. One travel manager ticks the news box on 9 March and objects in May (C236).
- Late April: a card number typed into support chat; the tool hides card numbers from the next day (C238).
- Misuse: one page of rules in April, with a flag at more than 20 bookings in a company's first three days. May: 26 rides on a stolen card, a Tuesday; an events firm's 30 rides paused on the Thursday and freed within two hours. Appeals go to the head of Larkway for Business. After that, a new company over 20 bookings pays for its first rides in advance and gets a same-day look (C239).
- Design critique every two weeks (C052). Friday triage: nine bugs in 25 minutes (C187). Debt list: eleven items (C045).

## Added on 31 December
- AI in the December interviews: an AI tool writes up 16 of the 18 recordings; two people decline and Sam takes notes by hand. The AI summary puts price first; the recordings show certainty matters most. One invented line is found and removed. A simulated travel manager is used only to practice the questions. The privacy lead checked the tool first; the AI use policy followed in February (C252).
- Trial by hand, 5 to 16 January: operations staff phone drivers the evening before 60 rides from the email booking desk. The pass line, set first, is 57 of 60. The promised driver is on time for 58; two cancel late at night and are replaced by phone. Nadia backs the idea on 19 January, with overnight cover added (C251).

## Added on 1 January 2027
- Budget: the budget year runs July to June. Each May the CTO agrees on one budget for the product teams with the finance lead, in five lines: people, tools, hosting, AI use and outside help. Hosting and AI use are forecasts. Each lead may approve a purchase up to $500 alone; anything larger goes to the CTO, the budget owner. In January the CTO approves the contract developer from the outside help line. In February the tech lead approves $300 for a load testing tool the same afternoon. The April look at March, held by the team manager and the finance lead, shows coding agent spending up 30 percent, so the CTO moves unspent outside help money to AI use and writes down the reason (C253).
- How companies buy: in January Nadia writes one page. Most companies sign up online on the standard terms with a card on file. A company that wants a signed contract talks to an account manager and signs the same terms with a one-page order form. Larkway answers a tender only if Nadia agrees. In February legal counsel approves the standard contract: a first support reply within four hours and no uptime figure. Any change beyond the pricing page discount goes to Nadia; legal counsel approves changes to the wording. In April a freight company with 900 staff asks for a 99.9 percent uptime guarantee and group bookings by June. Nadia offers 99 percent of booking requests succeeding each month, with a service credit on that month's booking fees after a miss. Group bookings stay out of the contract. The company signs in May (C254).
- Laws list: in December Nadia and legal counsel write a nine-line list of laws, rules and contract duties. Seven lines point to planned work. Two have no capability: customer contracts that promise more than the law (owner: Nadia) and who Larkway may sell to (the finance lead checks each new company against the US sanctions list at sign-up). Legal counsel is the named watcher. The business sign-up form asks which country the company is in. Monday 6 July: a company based in Ireland asks for an account. By Friday 10 July legal counsel concludes that GDPR covers these bookings, adds a line owned by the privacy lead, who updates the privacy notice, and rechecks the accessibility line for the new country. The account opens Monday 20 July (C255).
- Leaving: in April a company closes its Business account, then its travel manager asks support for a list of every ride for an audit; Jess spends half a day pulling it by hand. In May Priya writes one page of leaving rules, approved by the privacy lead. A closed company can sign in read-only for 60 days and download rides as a CSV file and invoices as PDFs; then traveler names and trip details are deleted unless a legal hold applies, and invoices stay for the tax period. The export is live in June. After 12 months with no booking, a company's admins get emails 30 days and 7 days ahead, each with a button to keep the account, then it is closed. The Business plan has no monthly fee and there is no smaller plan. The close screen asks one optional question; Priya and the support lead read the answers on the first Monday of each month. By September, 14 companies have closed: six wanted group bookings, three price, two merged or shut down, three gave no reason (C256).
- Official demands for data: legal counsel writes a one-page rule in April. Every demand goes to the privacy lead at one address shown on the website; nobody hands over data on a call; urgent safety requests go to the safety line, which can reach legal counsel at night. Tuesday 16 June: a police officer phones support about a hotel theft and a rider's Saturday drop-off; the agent shares nothing and logs the call. 17 June: a court order asks for a year of the rider's trips and payments; legal counsel confirms it with the court clerk's office and the officer agrees in writing to that Saturday only. 18 June: Wen pulls two trips, sent by secure link; the rider is told the same day (C257).

## Incidents already told
Pilot Saturday night: booking down, fixed with a logged bypass, 23:02 to 23:55; reviewed and properly fixed on Sunday, the day before launch (C036). Drivers sent times an hour late on 9 March, the morning after the clocks change; fixed with a test, which stops a bad change in October (C177). Week two: payment webhook change, 50 minutes (journey). $9 airport quotes, Sev 2 (C087). A lost day of booking changes (C091). Maps provider outage, a Friday after launch, 4:40pm to 6:10pm: new quotes pause, booked rides go ahead (C092, C230). Five outside services: maps, payments, sign-in, text messages, the AI price model (C230). If payments is down, on-call can switch to taking bookings and charging cards later (C083, C230). A traveler tells the booking assistant they feel unsafe, one evening after launch, and the safety line replies within a minute and asks if it is safe to call (C231). Expired database certificate, Sev 1 (C187). Doubled bookings file, Sev 3 (C197). Stolen support sign-in, Tuesday 14 April at 9:41pm, account off at 9:52pm, security and legal told by 10:30pm, Sev 1 (C229). Outside on-call hours the sign-in system blocks a staff sign-in from a new country by itself. Device check at sign-in: code and live systems from January, the support portal from May (C233). Account manager's encrypted, locked laptop stolen, a Thursday in May at 1:10pm, access cut by 1:30pm, no one needed to be told (C233).

## City of Alder Falls
Maya (Product lead), Dev (Developer), Ruth (Records and privacy officer), Carlos (Permits manager and business owner), and the central IT office. Online permit applications are live by January. Home renovation permits launch on Tuesday 2 June, moved off a fee hearing day, with the on-call rotation agreed on 28 April. Translations: Spanish and Vietnamese.
