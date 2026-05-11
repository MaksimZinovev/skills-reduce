- inspired by: https://arxiv.org/html/2601.06002v2
- concepts:
  - effective and learnable Long CoT trajectories feature stable molecular-like structures
  - Deep Reasoning as Covalent Bonds
  - Self-Reflection as Hydrogen Bonds
  - Self-Exploration as Van der Waals Forces

## Deep Reasoning as Covalent Bonds
Deep reasoning forms the bone of the thought process, analogous to covalent bonds defining a molecule’s primary chain. It encodes strong logical dependencies (Step A must justify Step B), maintaining direction and continuity; breaking this bone undermines the following steps and destabilizes the answer. By contrast, “Normal Operation” corresponds to stable local bonds within each step, capturing routine computation and direct semantic expression.

## Self-Reflection as Hydrogen Bonds
Reflection is a key stabilizer. As proteins gain stability when chains fold and form intra-chain hydrogen bonds, reasoning stabilizes when later steps (e.g., Step 100) test, revise, or reinforce earlier premises (e.g., Step 10). These long-range links constrain drift and hallucination, turning a long sequence into a more self-consistent structure. If later checks fail to align with earlier commitments, the reasoning cannot “fold,” indicating a structural logical error.

## Self-Exploration as Van der Waals Forces
Exploration resembles transient Van der Waals interactions: it supports abductive and inductive moves by enabling low-commitment associations in semantic space, where concepts can drift, combine, and be probed before stronger constraints are enforced.

## Conflict between Two Stable Structures

Well-structured isomers perform effectively when their reasoning-key distributions align closely, but small structural shifts cause fragility and sharp performance losses.

Co-activating incompatible reasoning structures induces structural chaos that breaks coherence and degrades performance, proving that statistical similarity does not guarantee compatibility.

## Bond Type Annotation Prompt
You are an expert annotator. Classify the CURRENT STEP into exactly one of the following categories of reasoning/behavior:
• normal operation — Straightforward, direct operations (e.g., arithmetic, factual recall, simple step-by-step logic) without introducing new logical nodes.
• deep reasoning — Multi-step causal, deductive, or analogical thinking that extends the reasoning chain by introducing new logical nodes or hidden assumptions.
• self-reflection — commenting on its own thought process (e.g., confidence, strategy, uncertainty, mistakes, or reconsideration of earlier reasoning) and tracing back to previous logical nodes.
• exploration — generating new possibilities, hypotheses, or questions, branching into alternative paths rather than following a single conclusion.
Decision rules:
(1) If multiple categories seem to overlap, choose the most specific match based on intent:
– If the text is about reasoning itself → self-reflection.
– If the text is branching or speculating → exploration.
– If the text is extending the reasoning chain with deeper causality or hidden steps → deep reasoning.
– Otherwise, if it’s just direct calculation or straightforward logic → normal operation.
(2) Do not label based on correctness of the reasoning — only on the behavioral style of thinking.
(3) Ignore surface complexity (e.g., long math steps may still be normal operation if they are straightforward).
(4) If mixed, choose the dominant intent; break ties with this priority: self-reflection > exploration > deep reasoning > normal operation.
Output format (strict):
Return exactly one line and nothing else:

### Behavior: {normal operation

|
 deep reasoning
|
 self-reflection
|
 exploration}
PREVIOUS STEP:
{}
CURRENT STEP:
{}

## The keywords and corresponding replacements for the Deep Reasoning bond are provided in the boxes below:

Keywords for Deep Reasoning
otherwise / if not / or else
therefore / thus / hence
because / since / due to the fact that
so / in that case / that means
first / to start / firstly
next / then / after that
finally / in the end / at last
then / in that case / as a consequence
note / keep in mind / remember
notice that / take note / bear in mind
important / crucial / significant
actually / in fact / really
basically / essentially / fundamentally
think step by step / work through it step by step / go stepwise
let’s reason through this / let’s work through this / let’s think it through
carefully / with care / meticulously
logically / coherently / consistently
rigorously / systematically / by strict logic
assumption / premise / starting assumption
constraint / restriction / limitation
it implies that / it means that / it entails that
key insight / central idea / core insight
break it down / decompose it / split it up
The keywords and corresponding replacements for the Self-Reflection bond are listed in the box below:

## Keywords for Self-Reflection
wait, / hold on, / let’s slow down,
but / yet / though
however / nevertheless / yet
reflect / think back / pause to consider
verify / confirm / validate
double-check / recheck / verify again
reflection / introspection / self-examination
## Keywords for Self-Reflection (Continued)
introspect / look inward / self-examine
I might be wrong / I could be mistaken / I may be off
I could be in error / I might be misreading this / I may be overlooking a detail
I’m not sure / I’m uncertain / I’m not certain
I’m not fully confident / I can’t say with certainty / I have doubts
confidence / certainty / assurance
credence / confidence level / subjective probability
revise / adjust / update
modify / refine / rework
reconsider / rethink / take another look
check my assumptions / test my assumptions / validate my premises
audit my premises / question my starting points / recheck my presuppositions
self-critique / self-review / self-audit
self-correction / self-check / critical reflection
let me check / let me verify / let me double-check
alternatively / as an alternative / as another option
instead / in lieu of that / in place of that
conversely / on the flip side / the other way around
I’m struggling with / I’m wrestling with / I’m having a hard time with
The keywords and corresponding replacements for the Self-Exploration bond are listed in the box below:

## Keywords for Self-Exploration
maybe / perhaps / might be
now / at this point / right now
let’s / let us / we can
probably / likely / presumably
seems / appears / looks like
maybe not / perhaps not / possibly note
I’ll / we’ll / it helps to
consider/ think about / look at
assume / suppose / let’s say
if / provided that / in case
explore / look into / examine
probe / dig into / unpack
consider two cases / split into two cases / handle two scenarios
self-exploration / personal exploration / inner exploration
self-discovery / discovering myself / learning about myself
values / principles / priorities
I want / I’d like / I’m aiming to

## Prompt for Self-Reflection
Assume that you are a helpful assistant. You will receive a question and a previously reasoned rationale. If you can directly get the answer, please output the concise answer with
\
boxed{}. Otherwise, please reflect on the response and provide a self-reflection.
Here are some reasoning behavior definitions:
• normal operation — Straightforward, direct operations (e.g., arithmetic, factual recall, simple step-by-step logic) without introducing new logical nodes.
• deep reasoning — Multi-step causal, deductive, or analogical thinking that extends the reasoning chain by introducing new logical nodes or hidden assumptions.
• self-reflection — commenting on its own thought process (e.g., confidence, strategy, uncertainty, mistakes, or reconsideration of earlier reasoning) and tracing back to previous logical nodes.
• exploration — generating new possibilities, hypotheses, or questions, branching into alternative paths rather than following a single conclusion.
You should conduct self-reflection behavior now.
Please reflect on the response and provide a self-reflection.

## The prompt for the self-exploration state is as follows:

Prompt for Self-Exploration
Assume that you are a helpful assistant. You will receive a question and a previously reasoned rationale. If you can directly get the answer, please output the concise answer with
\
boxed{}. Otherwise, please explore a novel reasoning path in the response.
Here are some reasoning behavior definitions:
Prompt for Self-Exploration (Continued)
• normal operation — Straightforward, direct operations (e.g., arithmetic, factual recall, simple step-by-step logic) without introducing new logical nodes.
• deep reasoning — Multi-step causal, deductive, or analogical thinking that extends the reasoning chain by introducing new logical nodes or hidden assumptions.
• self-reflection — commenting on its own thought process (e.g., confidence, strategy, uncertainty, mistakes, or reconsideration of earlier reasoning) and tracing back to previous logical nodes.
• exploration — generating new possibilities, hypotheses, or questions, branching into alternative paths rather than following a single conclusion.
You should conduct exploration behavior now.
Please explore a novel reasoning path in the response.

The prompt for the normal-operation state is as follows:

## Prompt for Normal Operation
Assume that you are a helpful assistant. You will receive a question and a previously reasoned rationale. If you can directly get the answer, please output the concise answer with
\
boxed{}. Otherwise, please conduct normal operation on the response.
Here are some reasoning behavior definitions:
• normal operation — Straightforward, direct operations (e.g., arithmetic, factual recall, simple step-by-step logic) without introducing new logical nodes.
• deep reasoning — Multi-step causal, deductive, or analogical thinking that extends the reasoning chain by introducing new logical nodes or hidden assumptions.
• self-reflection — commenting on its own thought process (e.g., confidence, strategy, uncertainty, mistakes, or reconsideration of earlier reasoning) and tracing back to previous logical nodes.
• exploration — generating new possibilities, hypotheses, or questions, branching into alternative paths rather than following a single conclusion.
You should conduct normal operation behavior now.
Please conduct normal operation on the response.
The prompt for the deep-reasoning state is as follows:

## Prompt for Deep Reasoning
Assume that you are a helpful assistant. You will receive a question and a previously reasoned rationale. If you can directly get the answer, please output the concise answer with
\
boxed{}. Otherwise, please further deepen the reasoning on the response.
Here are some reasoning behavior definitions:
• normal operation — Straightforward, direct operations (e.g., arithmetic, factual recall, simple step-by-step logic) without introducing new logical nodes.
• deep reasoning — Multi-step causal, deductive, or analogical thinking that extends the reasoning chain by introducing new logical nodes or hidden assumptions.
• self-reflection — commenting on its own thought process (e.g., confidence, strategy, uncertainty, mistakes, or reconsideration of earlier reasoning) and tracing back to previous logical nodes.
• exploration — generating new possibilities, hypotheses, or questions, branching into alternative paths rather than following a single conclusion.
You should conduct deep reasoning behavior now.
Please further deepen the reasoning on the response.

## Prompt for Summarization
You are an expert summarizer. Below is a Long Chain-of-Thought reasoning trace generated by an AI model to solve a complex problem. Your task is to compress this reasoning process into a concise summary.
Input Long Chain-of-Thought Trace:
[Insert Full Trace Here]
Summary:
