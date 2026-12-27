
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

`html2htpy` will try to convert some Django template syntax to python code if Django is installed.

### Supported syntax:
#### For loops:
``` html title="input"
<div>
    {% for item in items %}
        {% for i in item %}
            <p>hi {{ i }}</p>
        {% endfor %}
    {% endfor %}
</div>
```

``` py title="html2htpy output"
from htpy import div, p

div[((p[f"hi {i}"] for i in item) for item in items),]
```

#### If statements:
``` html title="input"
<div>
    {% if state == 0 %}
        <p>hi {{ egg }}</p>
    {% elif state == 1 %}
        <p>hi {{ spam }}</p>
    {% endif %}
    <div class="egg {% if state %}spam{% endif %}">
        <p>hi {{ item }}</p>
    </div>
</div>
```

``` py title="html2htpy output"
from htpy import div, p

div[
    (p[f"hi {egg}"]) if state == 0 else (p[f"hi {spam}"]) if state == 1 else "",
    div(f".egg.{'spam' if state else ''}")[p[f"hi {item}"]],
]
```

#### {% url %} template tag:
``` html title="input"
<a href="{% url "add_spam" %}">Add spam</a>
```

``` py title="html2htpy output"
from django.urls import reverse
import htpy as h

h.a(href=reverse("add_spam"))["Add spam"]
```

#### {% static %} template tag:
``` html title="input"
<script type="text/javascript" src="{% static "egg.js" %}"></script>
```

``` py title="html2htpy output"
from django.templatetags.static import static
import htpy as h

h.script(type="text/javascript", src=static("egg.js"))
```

#### {% csrf_token %} template tag:
``` html title="input"
<form method="post">
    {% csrf_token %}
</form>
```

``` py title="html2htpy output"
from django.middleware import csrf
import htpy as h

h.form(method="post")[
    h.input(type="hidden", name="csrfmiddlewaretoken", value=csrf.get_token(request)),
]
```

#### Comments:
``` html title="input"
<div>
    {# inline comment #}
    <p>egg</p>
    {% comment %} multiline comment
    <div>
        <p>bacon</p>
        {% if state %}
            <p>egg</p>
        {% endif %}
        <p>spam</p>
    </div>
    {% endcomment %}
</div>
```

``` py title="html2htpy output"
import htpy as h

h.div[  # inline comment
    h.p["egg"],  # multiline comment", h.div[h.p["bacon"], "
    # (
    #  h.p["egg"], "
    # ) if state else "",
    # h.p["spam"]], "
]
```

#### Filters from django:s defaultfilters:
``` html title="input"
<div>
    <p>{{ value|add: "2" }}</p>
    <p>{{ value|lower }}</p>
</div>
```

``` py title="html2htpy output"
from django.template.defaultfilters import add
from django.template.defaultfilters import lower
from htpy import div, p

div[p[f"{add(value, '2')}"], p[f"{lower(value)}"]]
```

### Limitations

Other typical template syntax, such as `{% extend %}` and `{% include %}`, can not be transformed this way,
so you will often have to clean up a bit after `html2htpy` is done with its thing.

### Template Options

You have a couple of options regarding templates conversion with the `-t`/`--template` flag.
Options are `auto` (default), `django`, and `none`.

`--template=auto`:

Detects if Django is installed and converts Django template syntax found in the template if that is the case.
If Django is not installed template conversion will be skipped and all template tags will be left as strings.

`--template=django`:

Assumes Django is available and tries to convert Django template syntax.
If django is not installed `html2htpy` will crash.

`--template=none`:

Disable template syntax conversion. All template syntax will be left as strings in the htpy output.
