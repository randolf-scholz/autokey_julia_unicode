# Espanso script helpers

Keep scripts called by Espanso regex matches here. In an Espanso installation,
place the helpers under `scripts/` in its configuration directory and refer to
them with `%CONFIG%/scripts/` in the match YAML. The match can pass named regex
captures to a helper and insert the text it prints to standard output.
[Espanso script extension](https://espanso.org/docs/matches/extensions/#script-extension)
