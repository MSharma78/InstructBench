# Checks that the clash list works

from conflict import clashes

# known clashes (from google's list)
assert clashes("change_case:english_lowercase", "change_case:english_capital")
assert clashes("change_case:english_capital", "change_case:english_lowercase")

# our 2 extra clashes, both directions
assert clashes("startend:end_checker", "detectable_content:postscript")
assert clashes("detectable_content:postscript", "startend:end_checker")
assert clashes("change_case:english_lowercase", "detectable_format:multiple_sections")
assert clashes("detectable_format:multiple_sections", "change_case:english_lowercase")

# the same instruction twice
assert clashes("punctuation:no_comma", "punctuation:no_comma")

# 2 that can go together
assert not clashes("keywords:existence", "punctuation:no_comma")

print("All clash tests passed")