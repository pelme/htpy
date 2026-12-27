# Convert HTML to htpy code

Maybe you already have a bunch of HTML, or templates that you would like to migrate to htpy. We got you covered. This page describes how you can convert existing HTML to htpy code.

The utility command `html2htpy` ships with `htpy`, and can be used to transform existing HTML into Python code (htpy!).

Lets say you have an existing HTML file:

```html title="index.html"
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>htpy Recipes</title>
  </head>
  <body>
    <div id="header">
      <h1>Welcome to the cooking site</h1>
      <p>Your go-to place for delicious recipes!</p>
    </div>

    <div id="recipe-of-the-day" class="section">
      <h2>
        Recipe of the Day: <span class="highlight">Spaghetti Carbonara</span>
      </h2>
      <p>This classic Italian dish is quick and easy to make.</p>
    </div>

    <div id="footer">
      <p>&copy; 2024 My Cooking Site. All rights reserved.</p>
    </div>
  </body>
</html>
```

Now, if you run the command, it outputs the corresponding Python code (htpy).

```
$ html2htpy index.html
```

```py
from htpy import body, div, h1, h2, head, html, meta, p, span, title

html(lang="en")[
    head[
        meta(charset="UTF-8"),
        meta(name="viewport", content="width=device-width, initial-scale=1.0"),
        title["htpy Recipes"],
    ],
    body[
        div("#header")[
            h1["Welcome to the cooking site"], p["Your go-to place for delicious recipes!"]
        ],
        div("#recipe-of-the-day.section")[
            h2["Recipe of the Day: ", span(".highlight")["Spaghetti Carbonara"]],
            p["This classic Italian dish is quick and easy to make."],
        ],
        div("#footer")[p["© 2024 My Cooking Site. All rights reserved."]],
    ],
]
```

## Convert HTML snippets from the clipboard

This can be combined with other workflows in the way that you find most suitable.
For example, you might pipe from your clipboard to htpy, and optionally direct the output to a file.

### Linux

```
xclip -o -selection clipboard | html2htpy > output.py
```

### Mac

```
pbpaste | html2htpy > output.py
```

### Windows

```
powershell Get-Clipboard | html2htpy > output.py
```

## Converting Django templates

`html2htpy` will try to convert some Django template syntax to python code.
This utilizes Django:s template parser, so is only available if Django is installed.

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
    (p[f"hi {i}"] for i in item),
    form(method="post")[
        input(type="hidden", name="csrfmiddlewaretoken", value=csrf.get_token(request)),
    ],
    (p["egg"]) if state else "",
]
```

Only some common Django template syntax is supported, so you will often have to clean up a bit after `html2htpy` is done with its thing.

## VSCode Extension

If you are using VSCode, you can install the [html2htpy](https://marketplace.visualstudio.com/items?itemName=dunderrrrrr.html2htpy) extension to quickly convert HTML to htpy code.
