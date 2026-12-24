# Info Plugin

The **Info Plugin** enhances your content by processing GFM (GitHub Flavored Markdown) alerts and standard emoji codes.

<!-- START doctoc -->
<!-- END doctoc -->

## Features

### 1. GFM Alerts

Converts blockquotes with alert markers into styled message boxes.

**Markdown Input:**

```markdown
> [!NOTE]
> Useful information.

> [!TIP]
> Helpful advice.

> [!IMPORTANT]
> Crucial details.

> [!WARNING]
> Urgent info.

> [!CAUTION]
> Risk warning.
```

**HTML Output:**

```html
<div class="info-msg">
  <p>Useful information.</p>
</div>
<!-- etc -->
```

**Examples**

> [!NOTE]
> Useful information.

> [!TIP]
> Helpful advice.

> [!IMPORTANT]
> Crucial details.

> [!WARNING]
> Urgent info.

> [!CAUTION]
> Risk warning.

### 2. Emojis

Replaces common shortcodes with HTML entities or Unicode.

| Code          | Output   |
| :------------ | :------- |
| `arrow_right` | &#10145; |
| `arrow_left`  | &#11013; |
| `warning`     | &#9888;  |

**Example:**
`arrow_right <mark>warning Under Construction warning</mark> arrow_left`

**Output:**
:arrow_right: <mark>:warning: Under Construction :warning:</mark> :arrow_left:

## Configuration

Enable in your `fluid.cfg`:

```ini
[plugins]
enabled=..., info
```

---

> :note: **Note**
> due to the plugin is active, the shortcodes above are all without **colons** `:` before and after the shortcode-names (arrow_right, arrow_left, warning).
