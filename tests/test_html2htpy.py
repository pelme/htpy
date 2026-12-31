import html
import textwrap

import pytest

import htpy as h
from htpy.html2htpy import BlackFormatter, RuffFormatter, html2htpy


def test_convert_default_shorthand_id_and_class() -> None:
    input = """
        <div id="div-id" class="some-class other-class">
            <p>This is a paragraph.</p>
        </div>
    """

    actual = html2htpy(input, import_mode="no")
    expected = 'div("#div-id.some-class.other-class")[p["This is a paragraph."]]'

    assert actual == expected


def test_convert_explicit_id_class_syntas() -> None:
    input = """
        <div id="div-id" class="some-class other-class">
            <p>This is a paragraph.</p>
        </div>
    """

    actual = html2htpy(input, shorthand_id_class=False, import_mode="no")
    expected = 'div(id="div-id", class_="some-class other-class")[p["This is a paragraph."]]'

    assert actual == expected


nested_html = """
    <div>
        <p>This is a <span>nested</span> element.</p>
        <p>Another <a href="#">nested <strong>tag</strong></a>.</p>
    </div>
"""


def test_convert_nested_element_without_formatting() -> None:
    actual = html2htpy(nested_html, formatter=None, import_mode="no")

    expected = (
        "div["
        'p["This is a ", span["nested"], " element."], '
        'p["Another ", a(href="#")["nested ", strong["tag"]], "."]'
        "]"
    )

    assert actual == expected


def test_convert_nested_element_ruff_formatting() -> None:
    actual = html2htpy(nested_html, formatter=RuffFormatter(), import_mode="no")
    assert actual == textwrap.dedent(
        """\
        div[
            p["This is a ", span["nested"], " element."],
            p["Another ", a(href="#")["nested ", strong["tag"]], "."],
        ]
        """
    )


def test_convert_nested_element_black_formatting() -> None:
    actual = html2htpy(nested_html, formatter=BlackFormatter(), import_mode="no")
    assert actual == textwrap.dedent(
        """\
        div[
            p["This is a ", span["nested"], " element."],
            p["Another ", a(href="#")["nested ", strong["tag"]], "."],
        ]
        """
    )


def test_convert_nested_element___import_mode_yes() -> None:
    actual = html2htpy(nested_html, import_mode="yes")
    assert actual == (
        "from htpy import a, div, p, span, strong\n"
        "div["
        'p["This is a ", span["nested"], " element."], '
        'p["Another ", a(href="#")["nested ", strong["tag"]], "."]'
        "]"
    )


def test_convert_nested_element___import_mode_h() -> None:
    actual = html2htpy(nested_html, import_mode="h")
    assert actual == (
        "import htpy as h\n"
        "h.div["
        'h.p["This is a ", h.span["nested"], " element."], '
        'h.p["Another ", h.a(href="#")["nested ", h.strong["tag"]], "."]'
        "]"
    )


def test_convert_custom_element_include_imports() -> None:
    input = '<custom-element attribute="value">Custom content</custom-element>'
    actual = html2htpy(input, import_mode="yes")

    assert actual == (
        'from htpy import custom_element\ncustom_element(attribute="value")["Custom content"]'
    )


def test_convert_self_closing_tags() -> None:
    input = """
        <img src="image.jpg" alt="An image" />
        <br />
        <input type="text" />
    """

    actual = html2htpy(input, import_mode="no")

    assert actual == '[img(src="image.jpg", alt="An image"),br,input(type="text")]'


def test_convert_attribute_with_special_characters() -> None:
    input = """<img src="path/to/image.jpg" alt="A <test> & 'image'" />"""
    actual = html2htpy(input, import_mode="no")
    assert actual == """img(src="path/to/image.jpg", alt="A <test> & 'image'")"""


def test_convert_ignores_comments() -> None:
    input = """
    <!-- This is a comment -->
    <div>Content <!-- Another comment --> inside</div>
    """
    actual = html2htpy(input, import_mode="no")
    assert actual == 'div["Content ", " inside"]'


def test_convert_special_characters() -> None:
    input = """
    <p>Special characters: &amp; &lt; &gt; &quot; &apos; &copy;</p>
    """

    actual = html2htpy(input, import_mode="no")
    assert actual == 'p["Special characters: & < > \\" \' ©"]'


def test_convert_f_string_escaping() -> None:
    input = """
        <p>{{ variable }} is "a" { paragraph } {{ variable.with.attrib }}.</p>
    """

    actual = html2htpy(input, import_mode="no")
    expected = r'p[f"{ variable } is \"a\" {{ paragraph }} { variable.with.attrib }."]'

    assert actual == expected


def test_convert_script_tag() -> None:
    input = """
        <script type="text/javascript">alert('This is a script');</script>
    """

    actual = html2htpy(input, import_mode="no")
    assert actual == """script(type="text/javascript")["alert('This is a script');"]"""


def test_convert_style_tag() -> None:
    input = """
        <style>body { background-color: #fff; }</style>
    """
    actual = html2htpy(input, import_mode="no")
    assert actual == """style["body { background-color: #fff; }"]"""


def test_convert_html_doctype() -> None:
    input = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Test Document</title>
        </head>
        <body>
            <h1>Header</h1>
            <p>Paragraph</p>
        </body>
        </html>
    """

    actual = html2htpy(input, import_mode="no")
    expected = """html[head[title["Test Document"]], body[h1["Header"], p["Paragraph"]]]"""

    assert actual == expected


def test_convert_empty_elements() -> None:
    input = """
        <div></div>
        <p></p>
        <span></span>
    """

    actual = html2htpy(input, import_mode="no")
    assert actual == "[div,p,span]"


def test_convert_void_elements() -> None:
    input = """
        <div>
        <div>
            <input type="text" />
        </div>

        <div>
            <input type="text">
        </div>
    </div>
    """

    actual = html2htpy(input, import_mode="no")
    assert actual == 'div[div[input(type="text")], div[input(type="text")]]'


def test_convert_custom_tag() -> None:
    input = """
        <custom-element attribute="value">Custom content</custom-element>
    """

    actual = html2htpy(input, import_mode="no")
    assert actual == """custom_element(attribute="value")["Custom content"]"""


def test_convert_malformed_html() -> None:
    input = """
        <div>
            <p>Paragraph without closing tag
            <div>Another div</p>
        </div>
    """

    with pytest.raises(Exception) as e:
        html2htpy(input)

    assert "Closing tag p does not match the currently open tag (div)" in str(e.value)


def test_convert_attributes_without_values() -> None:
    input = """
        <input type="checkbox" checked />
        <option selected>Option</option>
    """
    actual = html2htpy(input, import_mode="no")
    assert actual == """[input(type="checkbox", checked=True),option(selected=True)["Option"]]"""


def test_convert_complex_section() -> None:
    input = """
        <section class="hero is-fullheight is-link">
            <div class="hero-body">
                <div class='container'>
                    <p class="subtitle is-3 is-spaced">Welcome</p>
                    <p class="title is-1 is-spaced">Student code: {{student_code}}</p>
                </div>
            </div>
        </section>
    """

    actual = html2htpy(input, shorthand_id_class=False, import_mode="no")
    expected = (
        'section(class_="hero is-fullheight is-link")['
        'div(class_="hero-body")['
        'div(class_="container")['
        'p(class_="subtitle is-3 is-spaced")["Welcome"], '
        'p(class_="title is-1 is-spaced")[f"Student code: {student_code}"]'
        "]"
        "]"
        "]"
    )

    assert actual == expected


def test_reserved_keyword_attributes() -> None:
    actual = html2htpy('<img class="foo" del="x">', shorthand_id_class=False, import_mode="no")
    expected = 'img(class_="foo", del_="x")'

    assert actual == expected


def test_dict_attributes() -> None:
    actual = html2htpy(
        '<img src="bar.gif" @a-b="c" @d>',
        shorthand_id_class=False,
        import_mode="no",
    )
    expected = 'img(src="bar.gif", {"@a-b": "c", "@d": True})'

    assert actual == expected


def test_shorthand_contains_hashtag() -> None:
    actual = html2htpy(
        '<div id="a" class="bg-gradient-to-tr from-[#ff80b5] to-[#9089fc]"></div>',
        shorthand_id_class=True,
        import_mode="no",
    )

    assert actual == 'div(id="a", class_="bg-gradient-to-tr from-[#ff80b5] to-[#9089fc]")'


def test_shorthand_contains_dot() -> None:
    actual = html2htpy(
        '<div id="a" class="w-[50.0625rem]"></div>',
        shorthand_id_class=True,
        import_mode="no",
    )

    assert actual == 'div(id="a", class_="w-[50.0625rem]")'


def test_del_tag_is_replaced_with_del_() -> None:
    actual = html2htpy(
        "<div><del>deleted</del></div>",
        shorthand_id_class=True,
        import_mode="yes",
    )

    assert actual == 'from htpy import del_, div\ndiv[del_["deleted"]]'


def test_convert_stripping_simple_whitespace() -> None:
    actual = html2htpy(
        "<p>      \t\t\nHi\n\n\t  </p>",
        import_mode="no",
    )

    assert actual == 'p["Hi"]'


def test_convert_pre_element_retains_all_whitespace() -> None:
    actual = html2htpy(
        textwrap.dedent(
            """\
            <pre>
            hello,   fellow   programmer.

            This   element   retains   newlines   and   whitespace.
            </pre>
            """
        ),
        import_mode="no",
    )

    assert actual == textwrap.dedent(
        '''\
        pre["""hello,   fellow   programmer.

        This   element   retains   newlines   and   whitespace."""]'''
    )


def test_convert_django_template_for_loop() -> None:
    actual = html2htpy(
        """
        <div>
            {% for item in items %}
                <p>hi {{ item }}</p>
            {% endfor %}
        </div>
        """,
        import_mode="no",
        django=True,
        formatter=RuffFormatter(),
    )

    assert actual == 'div[(p[f"hi {item}"] for item in items),]\n'


def test_convert_django_template_nested_for_loop() -> None:
    actual = html2htpy(
        """
        <div>
            {% for item in items %}
                {% for i in item %}
                    <p>hi {{ i }}</p>
                {% endfor %}
            {% endfor %}
        </div>
        """,
        import_mode="no",
        django=True,
        formatter=RuffFormatter(),
    )

    assert actual == 'div[((p[f"hi {i}"] for i in item) for item in items),]\n'


def test_convert_django_template_if() -> None:
    actual = html2htpy(
        """
        <div>
            {% if state %}
                <p>hi {{ item }}</p>
            {% endif %}
        </div>
        """,
        import_mode="no",
        django=True,
        formatter=RuffFormatter(),
    )

    assert actual == 'div[(p[f"hi {item}"]) if state else "",]\n'


def test_convert_django_template_elif() -> None:
    actual = html2htpy(
        """
        <div>
            {% if state == 0 %}
                <p>hi {{ egg }}</p>
            {% elif state == 1 %}
                <p>hi {{ spam }}</p>
            {% endif %}
        </div>
        """,
        import_mode="no",
        django=True,
        formatter=RuffFormatter(),
    )

    assert (
        actual
        == 'div[(p[f"hi {egg}"]) if state == 0 else (p[f"hi {spam}"]) if state == 1 else "",]\n'
    )


def test_convert_django_template_inline_if() -> None:
    actual = html2htpy(
        """
        <div class="egg {% if state %}spam{% endif %}">
            <p>hi {{ item }}</p>
        </div>
        """,
        import_mode="no",
        django=True,
        formatter=RuffFormatter(),
    )

    assert actual == "div(f\".egg.{'spam' if state else ''}\")[p[f\"hi {item}\"]]\n"


def test_convert_django_template_url() -> None:
    actual = html2htpy(
        """
        <a href="{% url "move_spam" %}">Add spam</a>
        """,
        import_mode="h",
        django=True,
        formatter=RuffFormatter(),
    )

    assert actual == textwrap.dedent("""\
    from django.urls import reverse
    import htpy as h

    h.a(href=reverse("move_spam"))["Add spam"]
    """)


def test_convert_django_template_static() -> None:
    actual = html2htpy(
        """
        <script type="text/javascript" src="{% static "egg.js" %}"></script>
        """,
        import_mode="h",
        django=True,
        formatter=RuffFormatter(),
    )

    assert actual == textwrap.dedent("""\
    from django.templatetags.static import static
    import htpy as h

    h.script(type="text/javascript", src=static("egg.js"))
    """)


def test_convert_django_template_csrf() -> None:
    actual = html2htpy(
        """
        <form method="post">
            {% csrf_token %}
        </form>
        """,
        import_mode="h",
        django=True,
        formatter=RuffFormatter(),
    )

    assert actual == textwrap.dedent("""\
    from django.middleware import csrf
    import htpy as h

    h.form(method="post")[
        h.input(type="hidden", name="csrfmiddlewaretoken", value=csrf.get_token(request)),
    ]
    """)


def test_convert_django_template_comments() -> None:
    actual = html2htpy(
        """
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
        """,
        import_mode="h",
        django=True,
        formatter=RuffFormatter(),
    )

    assert (
        actual
        == """\
import htpy as h

h.div[  # inline comment
    h.p["egg"],  # multiline comment", h.div[h.p["bacon"], "
    # (
    #  h.p["egg"], "
    # ) if state else "",
    # h.p["spam"]], "
]\n"""
    )


def test_convert_django_template_filters() -> None:
    actual = html2htpy(
        """
        <div>
            {{ value|add: "2" }}
        </div>
        """,
        import_mode="h",
        django=True,
        formatter=RuffFormatter(),
    )

    assert actual == textwrap.dedent("""\
    from django.template.defaultfilters import add
    import htpy as h

    h.div[f" {add(value, '2')}"]
    """)


def test_convert_django_template_filters2() -> None:
    actual = html2htpy(
        """
        <div>
            {{ value|lower }}
        </div>
        """,
        import_mode="h",
        django=True,
        formatter=RuffFormatter(),
    )

    assert actual == textwrap.dedent("""\
    from django.template.defaultfilters import lower
    import htpy as h

    h.div[f" {lower(value)}"]
    """)


def test_convert_pre_element_retains_whitespace_only_text() -> None:
    actual = html2htpy(
        '<pre><code><span class="k">FROM</span><span class="w"> </span>'
        '<span class="s">fedora:42</span></code></pre>',
        shorthand_id_class=True,
        import_mode="no",
    )

    assert actual == 'pre[code[span(".k")["FROM"], span(".w")[" "], span(".s")["fedora:42"]]]'


def test_convert_pre_element_retains_newline_between_elements() -> None:
    actual = html2htpy("<pre><span>a</span>\n<span>b</span></pre>", import_mode="no")

    assert actual == 'pre[span["a"], """\n""", span["b"]]'


def test_convert_whitespace_only_text_outside_pre_is_dropped() -> None:
    actual = html2htpy("<div>\n  <span> </span>\n  <p>a</p>\n</div>", import_mode="no")

    assert actual == 'div[span, p["a"]]'


@pytest.mark.parametrize(
    "value",
    ['it\'s a "test"', 'x+__import__("os")+x\'', "a\\nb \\", "line one\nline two"],
)
def test_attribute_and_text_values_are_escaped(value: str) -> None:
    escaped = html.escape(value)
    actual = html2htpy(
        f'<div title="{escaped}">{escaped}</div>',
        import_mode="h",
    )

    element = eval(actual.removeprefix("import htpy as h\n"), {"h": h})

    assert str(element) == str(h.div(title=value)[value])


@pytest.mark.parametrize("tag", ['x;__import__("os")', "x(1)", "a.b"])
def test_invalid_tag_name_is_rejected(tag: str) -> None:
    with pytest.raises(Exception, match="Invalid tag name"):
        html2htpy(f"<{tag}>hi</{tag}>")


def test_id_shorthand_is_escaped() -> None:
    actual = html2htpy('<div id="a&quot;+b+&#39;">x</div>', import_mode="h")

    element = eval(actual.removeprefix("import htpy as h\n"), {"h": h})

    assert str(element) == str(h.div(id="a\"+b+'")["x"])


@pytest.mark.parametrize("id_", ["a b", "a\nb", "a.b", "a#b"])
def test_id_not_usable_as_shorthand(id_: str) -> None:
    actual = html2htpy(f'<div id="{id_}" class="c\n  d">x</div>', import_mode="h")

    element = eval(actual.removeprefix("import htpy as h\n"), {"h": h})

    assert str(element) == str(h.div(id=id_, class_="c\n  d")["x"])


def test_multiline_class_shorthand() -> None:
    actual = html2htpy('<div class="c\n  d">x</div>', import_mode="no")

    assert actual == 'div(".c.d")["x"]'


def test_django_variable_after_backslash() -> None:
    actual = html2htpy('<input pattern="\\d{{ n }}">', import_mode="no", django=True)

    assert actual == 'input(pattern=f"\\\\d{n}")'
