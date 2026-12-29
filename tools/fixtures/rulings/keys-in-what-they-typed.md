# Ruling: which words are left out as a key

What the person typed goes on a Card and into the history as they typed it, and a key among it does not. Where the two meet, the text can err in two directions: a key stands on the Card, or a word that is no key is gone from it. Two reviews in a row found one of each at the same place.

A key of a form that is known is left out, and so is a value that stands after a key's name and reads as nothing else. Everything else stays as typed, a key among it too: the person hears each time that a password, or a key of a form that is not known, may still stand there, while nobody would notice that a word they agreed to is missing.

| In what they typed | On the Card and in the history | Fixed by |
|---|---|---|
| a key by its first signs, its length and its letters | left out whole, its dots included, and its letters alone when it has no digit | `test_what_looks_like_a_key_and_what_does_not` in tools/test_ddl_gate.py |
| a private key from its first line to its last, or its first line with the key after it | left out whole | the same |
| a value of 20 characters or more, with a letter, after a key's name: secret, token, credential or a kind of key `NAMED_KEY` lists, as a setting, in JSON, YAML, XML or code, after `--api-key`, `Bearer` or `APIキーは`; in quotes it goes to the closing one, whatever signs it has | the name stays, the value is left out | the same, and `test_a_key_in_a_line_of_settings_or_code_and_what_only_looks_like_one` |
| such a value that is a path, a file, a reference (`process.env.SERVICE_KEY`, `${…}`), an address or a pattern, or reads as words: runs of letters and numbers that each could be a word (`PrimaryBackground2026`) | stays; of 50,000 random keys of 32 characters 3 read so, of 40 characters with `/` and `+` 8, of 20 characters about 100 | the same two |
| a setting whose name only begins with such a word (`token_color`, `max_tokens`, `tokenizer`) | stays | the same |
| a sample of a guide, by a word in it (`example`, `sample`, `dummy`, `placeholder`, `changeme`, `your` between hyphens) or one sign eight times in a row | stays, a real key that holds such a word by chance too | the same |
| a password, or a key that neither its form nor its name shows | stays | the same |
| a key was left out of a Card | the person hears it in the same call, and again when the call is made once more | `test_opencode_a_key_they_pasted_stands_on_no_card` in tools/test_ddl_gate.py |

A review that finds a key of no known form and no name on a Card names what this ruling leaves there on purpose. One that finds a word gone which is no key names a defect.
