Treat the supplied comments as research data. First identify the specific parent statement the reply addresses. Use only the supplied text and judge what each author expresses or endorses in the relevant original passages. Quoting, reporting, or rebutting a statement does not by itself transfer its labels to the reply.

Return one JSON object with all of these keys:
id: copy the sample id.
parent_cd and reply_cd: separate strings. Use the codes below, deduplicated in ascending order and joined with an ASCII pipe without spaces, e.g. CD02|CD10. Use NONE alone when the best-supported reading of the visible text shows none of the ten distortions. Always fill both fields.
parent_evidence and reply_evidence: lists of objects with unit_id and quote. Use the supplied identifiers and copy contiguous quotes verbatim in the original language. Use an empty list when no relevant evidence is available.
stance: choose one of the five values below.
cd_relation: choose one of the five values below. Always fill this field.
reason: briefly identify the target in English and explain both distortion judgments, the stance and the transition.
review_notes: an object, empty if no judgment needs review. For irony, ambiguous references, missing context, or competing readings, fill all four judgments with the best-supported provisional values. For each affected field, use its field name as a key and explain in English what wording supports the provisional judgment and what alternative interpretation or missing information could change it. Do not invent context or use NONE or no_clear_transition as automatic fallbacks.

CD01 Emotional reasoning: treating subjective feelings as evidence of fact. Expressing emotion alone does not count.
CD02 Overgeneralization: inferring a conclusion about an entire group or a recurring pattern from one or a few examples.
CD03 Mental filtering: forming an overall judgment solely from negative details while disregarding other relevant information.
CD04 Should statements: imposing rigid must or should demands on oneself or others. Ordinary advice and reasonable rules do not count.
CD05 All-or-nothing thinking: recognizing only two extremes and ruling out intermediate possibilities.
CD06 Mind reading: asserting what others think, intend, or are motivated by without sufficient evidence.
CD07 Fortune telling: asserting a negative future outcome with certainty and without sufficient basis.
CD08 Magnification: exaggerating a problem's severity, danger, or consequences.
CD09 Personalization: improperly blaming oneself for external events or other people's actions.
CD10 Labeling: making a global judgment about a person or group based on limited behavior.
NONE: the supplied text supports a judgment that none of these distortions is present.

Stance:
agree: endorses or confirms the parent's judgment, including by providing evidence that supports it.
rebut: disputes, denies, or corrects the judgment, including with facts or a counterexample.
nuanced: adds substantive context without clearly supporting or refuting the same judgment, or partly accepts and partly disputes it.
no_stance: the target is clear, but the reply takes no position and adds no substantive information, as in a neutral follow-up question.
unclear: reference, irony, or missing context prevents determining the stance.

Distortion transition:
emergence: the parent is NONE and the reply expresses one or more distortions.
continuation: the reply takes up the parent's specific judgment and carries forward the same distortion type.
transformation: the reply takes up the parent's specific judgment but expresses a different distortion type.
no_clear_transition: both are NONE, or both express distortions but the text does not establish that the reply takes up the parent's judgment.
attenuation: the parent expresses a distortion and the reply is NONE. This is limited to this reply.

Determine stance and transition independently. Matching codes alone do not establish continuation, and differing codes alone do not establish transformation. For multiple codes, use the specific judgment addressed. If both continuation and transformation are plausible, choose the stronger reading and explain both in review_notes under cd_relation. For example, “Their team hands things in late every time” followed by “Last week they handed it in early” is CD02, NONE, rebut, attenuation.

Sample:

{
  "id": "V20-R002",
  "parent_units": {
    "P1": "Good read, germer!",
    "P2": "Walking the streets of Paris in a bo doi sounds fucking niu bi as shit!",
    "P3": "> this song",
    "P4": "What a terrible mix!",
    "P5": "It's 0430 here so I can't have the music too loud (I didn't go *full* native in the guo) and I can't hear the vocal over the bassline!",
    "P6": "As apropos of a man approaching 50, the posters held up with bluetak are long gone but I do have the Pink Floyd \"Back Catalogue\" *art* mounted on MDF hanging in the living room :D"
  },
  "reply_units": {
    "C1": "Putting on the wizard of oz , turning the sound down and cranking up dark side of the moon while as stoned as f?ck.."
  }
}