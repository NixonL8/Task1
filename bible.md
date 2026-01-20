# RULE START
rule_id: SCI-01
category: Date Formatting
triggers: '90s, 90's, 2000's, 80s, roughly 2020
instruction: Use full 4-digit years. Do not use apostrophes for decades. Avoid vague dates.
exceptions: None
test_input: Back in the '90s.
test_output: During the 1990s.

# RULE START
rule_id: SCI-02
category: Precision
triggers: about, approximately, roughly, around, huge, tiny
instruction: Avoid vague quantifiers and subjective sizes. Replace with specific values or placeholders like "[INSERT VALUE]" or "[INSERT DIMENSIONS]".
exceptions: None
test_input: It was a huge increase of about 10%.
test_output: It was a significant increase of [INSERT EXACT VALUE]%.

# RULE START
rule_id: SCI-03
category: Formal Tone
triggers: can't, won't, didn't, isn't, it's, doesn't, e.g., i.e.
instruction: Do not use contractions or Latin abbreviations. Spell everything out ('cannot', 'for example').
exceptions: None
test_input: It can't happen, e.g., error.
test_output: It cannot happen, for example, error.

# RULE START
rule_id: SCI-04
category: Objectivity
triggers: surprisingly, obviously, clearly, amazingly, unfortunately
instruction: Remove emotive adverbs entirely. Keep the tone neutral and data-driven.
exceptions: None
test_input: Surprisingly, the data matched.
test_output: The data matched.

# RULE START
rule_id: SCI-05
category: Rhetorical Questions
triggers: ?
instruction: Do not use rhetorical questions. Rewrite them as direct statements. (e.g., "Why X?" -> "The cause of X is...").
exceptions: None
test_input: Why did it fail?
test_output: The cause of the failure is [INSERT CAUSE].