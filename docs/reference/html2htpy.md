
# The html2htpy CLI tool

The `html2htpy` command converts HTML code to htpy Python code.

Looking to convert existing HTML? See the [Convert HTML to htpy guide](../how-to/convert-html.md).

!!! warning "Security considerations"
    html2htpy is meant to be used with trusted content only. That means something like HTML files and templates from your project. It also assumes that you look at the code before it is being run. html2htpy produces htpy Python code on a best effort basis.

    The current implementation of html2htpy is vulnerable to injection attacks that can produce Python code that does execute arbitrary code. Contributions/improvements to html2htpy are always welcome but these problems will not be consider a security bug. See [issue #185](https://github.com/pelme/htpy/issues/185) for more details.
```
usage: html2htpy [-h] [-f {auto,ruff,black,none}] [-t {auto,django,none}] [-i {yes,h,no}] [--no-shorthand] [input]

positional arguments:
  input                 Input HTML file, e.g. home.html. Optional. If not specified, html2htpy will read from stdin.

options:
  -h, --help            show this help message and exit
  -f, --format {auto,ruff,black,none}

                        Format the output code with a code formatter.

                        auto (default):
                          - If black is installed (exists on PATH), use `black` for formatting.
                          - If ruff is installed (exists on PATH): Use `ruff format` for formatting.
                          - If neither black or ruff is installed, do not perform any formatting.

                        black:
                          Use the black formatter (https://black.readthedocs.io/en/stable/).

                        ruff:
                          Use the ruff formatter (https://docs.astral.sh/ruff/formatter/).

                        none:
                          Do not format the output code at all.
  -t, --template {auto,django,none}

                        Convert django template syntax to python.

                        auto (default):
                          - If django is installed, use `django` to handle template syntax.
                          - If django is not installed, do not handle django template syntax.

                        django:
                          Handle django template syntax.

                        none:
                          Do not handle django template syntax.
  -i, --imports {yes,h,no}

                        Specify formatting for imports.

                        yes (default):
                            Add `from htpy import div, span` for all found elements.
                        h:
                            Add a single `import htpy as h`.
                            Reference elements with `h.div`, `h.span`.
                        no:
                            Do not add imports.
  --no-shorthand        Use explicit `id` and `class_` kwargs instead of the shorthand #id.class syntax.
```

## Import Options

You have a couple of options regarding imports with the `-i`/`--imports` flag.
Options are `yes` (default), `h`, `no`.

#### Module import of htpy: `--imports=h`

This mode will use `import htpy as h` instead of importing individual elements from htpy.

```py title="$ html2htpy --imports=h example.html"
import htpy as h

h.section("#main-section.hero.is-link")[h.p(".subtitle.is-3.is-spaced")["Welcome"]]
```

## id/classes conversion

html2htpy supports multiple modes to handle id/class conversions:

```html title="example.html"
<section id="main-section" class="hero is-link">
  <p class="subtitle is-3 is-spaced">Welcome</p>
</section>
```

### Shorthand
By default, id/classes will be converted to the shorthand notation:

```py title="$ html2htpy example.html"
from htpy import p, section

section("#main-section.hero.is-link")[p(".subtitle.is-3.is-spaced")["Welcome"]]
```

### Explicit id/class attributes

Use the `--no-shorthand` flag to get explicit `id` and `class_` asttributes:

```py title="$ html2htpy --no-shorthand example.html"
from htpy import p, section

section(id="main-section", class_="hero is-link")[p(class_="subtitle is-3 is-spaced")["Welcome"]]
```

## Django template conversion

`html2htpy` will try to convert some Django template syntax to python code if django is installed.

```html title="example.html"
<div>
    {% for i in item %}
        <p>hi {{ i }}</p>
    {% endfor %}

    <form method="post">
        {% csrf_token %}
    </form>

    {% if state %}
        <p>egg</p>
    {% endif %}
</div>
```

```py title="$ html2htpy example.html"
from django.middleware import csrf
from htpy import div, form, p

div[
    (p[f"hi { i }"] for i in item),
    form(method="post")[
        input(type="hidden", name="csrfmiddlewaretoken", value=csrf.get_token(request)),
    ],
    (p["egg"]) if state else "",
]
```

To disable this behavior pass `--template=none` to `html2htpy`.
