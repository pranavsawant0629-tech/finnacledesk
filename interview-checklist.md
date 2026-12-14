# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Module 1 : The architecture has a chat page , backend server , handle() function and ai agent tool . Each component is modular so it is easy to test and maintain 

Module 3a : Built an MCP server tool without interfering with the resy=t of the architecture . 

Module 3b : MCP tools and an AI agent built using LangGraph. The agent decides when to call a tool and when to respond, while keeping the workflow structured and easy to manage. 

Module 6 : The system now has evaluation runner and GitHub Actions workflow. The evals run in replay mode, allowing GitHub to test the AI system automatically without making live Gemini API calls.

2.Module 2 : I use handbook search to retrieve relevant rules and quote their rule IDs in the response. A validation step checks that the quoted IDs exist in the retrieved results and removes fabricated IDs. Evals help measure the accuracy of the responses. 

Module 6 : the use of automated evals to check whether the AI gives the expected decisions for different scenarios. Also added normal meal receipt and hidden-instruction receipt cases to ensure correct approval and manager review decisions.

3.Module 3a : Tool is not allowed to access another employee's expense claims . it gets the employee id from system metadate (sso as an eg) and not from model itself . Does not take employee ID as an input so the private data is secured . 

Module 3b : MCP tools and an AI agent built using LangGraph. The agent decides when to call a tool and when to respond, while keeping the workflow structured and easy to manage. 

Module 5 :  to make unauthorised or repeated claim decisions. Manager approval links are protected using hmac signs, and only the 1st decision is recorded. Any modified or already used link is rejected.

Module 4 : not allowed to make the final claim approval decision. It only reads the receipt, while Python checks the meal limit, deadline and duplicates. Anything uncertain goes to a manager instead of being automatically approved. 


4.Module 1 :I used the retry mech in gemini_client.py . the system make max 3 attempts and uses expotential backoff . Incase of all all attempts failure , it gives a geminiapierror instead of crashing 

Module 6 : replay mode, where Gemini's previous responses are stored and reused instead of making live API calls. This means GitHub tests don't depend on API availability or quota limits.

5.Module 1 : The system uses made-up data for testing. API keys are stored securely in env , and the asker is never taken directly from the user's message to prevent identity manipulation.
Module 3a : The system uses synthetic employee and expense data for testing, it fetches only the asking employee's claims, keeping private employee information restricted to the correct user.

6. Module 2 : My system uses vector similarity search with top-k retrieval to find relevant handbook rules, sets for fast rule-ID and duplicate checks, and a graph-based agent workflow to control execution. It also uses exponential backoff for API retries and a state machine to manage claim approvals and rejections.

Module 3b : I used a LangGraph graph with model and tool nodes connected through condition based edges to control the agent's workflow, used regex to detect other employees' IDs before any AI call, preventing unauthorised access.

Module 4 : I used a set of `(vendor, date)` pairs to identify duplicate claims. Vendor names are normalised before comparison, making each duplicate check a quick lookup, even when there are many previous claims.

Module 5 : HMAC-SHA256 to sign approval links and hmac.compare_digest() to securely verify signatures ,conditional database UPDATE to ensure that only the 1st manager click is recorded, even if multiple clicks happen at once.

7.Module 1 : Gemini gave real response using 44 input tokens and 38 output tokens making a total of 82 tokens.

Module 2 :One answer used 786 tokens and took 1.36 seconds (0.79s search + 0.57s Gemini).
Estimated cost was around $0.00007 per answer, making it very inexpensive.
Module 3a :  One chat request used 744 tokens and took approximately 2 seconds end-to-end (0.96s search + 1.02s Gemini). Estimated cost was around $0.0002 per request.
Module 3b :  Answers used approximately 1,180–1,882 tokens and took 4–6 seconds end-to-end.
Estimated cost was around $0.0001–$0.0002. Most of the time and cost comes from the two AI calls.
Module 4 : Receipt reading used 1,534 tokens and took 1.62 seconds, costing approximately $0.0003–$0.0005. The confirmation and claim decision took 0.01 seconds, used zero tokens and required no AI call.


Module 6 : One answer costs under $0.001 (under a tenth of a cent) and takes 1.5 to 17 seconds, with most answers in the 3-4 second range. The desk runs on Google's free tier, so the actual cost is zero up to the quota limit. The LangSmith cost would match these figures if you're tracking there with the same pricing model.

8. Module 1 : I built the project module by module using Kiro . I used git to track changes, tested each implementation and reviewed Kiro's suggestions rather than accepting everything blindly.

Module 2: Implemented RAG based on the handbook . In this RAG raw text chunks and user queries are passed through an embedding model to convert them into numerical vectors, which are then stored and matched wrt cosine similarity search in a vector db . 

Module 3a : built the get_my_expense_claims MCP tool using Kiro. I followed the given requirements, tested it with different employee IDs and verified that employees could only access their OWN claims.

Module 3b : Built the guardrails and AI agent using Kiro and langGraph, tested the working of tool calls, unauthorised requests were refused and the agent stopped after 4 AI calls.

Module 4: implemented decide_claim() in claim_rules.py using Kiro, added checks for meal limits, 30-day deadlines and duplicate claims, ensuring uncertain claims go to a manager. 

Module 5 : implemented secure approval links and manager decision handling in links.py. . making sure the first click is recorded . 

Module 6 : added two evaluation scenarios in evals/scenarios.yaml: a normal meal receipt and a hidden-instruction receipt, used Kiro to implement them and GitHub Actions to automatically run the evals whenever I push changes.