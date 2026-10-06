## UI Pro Max Search Results
**Domain:** ux | **Query:** form input label helper range number keypad settings
**Source:** ux-guidelines.csv | **Found:** 6 results

### Result 1
- **Category:** Forms
- **Issue:** Input Labels
- **Platform:** All
- **Description:** Every input needs a visible label
- **Do:** Always show label above or beside input
- **Don't:** Placeholder as only label
- **Code Example Good:** <label>Email</label><input>
- **Code Example Bad:** placeholder='Email' only
- **Severity:** High

### Result 2
- **Category:** Forms
- **Issue:** Input Types
- **Platform:** All
- **Description:** Use appropriate input types
- **Do:** Use email tel number url etc
- **Don't:** Text input for everything
- **Code Example Good:** type='email'
- **Code Example Bad:** type='text' for email
- **Severity:** Medium

### Result 3
- **Category:** Content
- **Issue:** Number Formatting
- **Platform:** All
- **Description:** Format large numbers for readability
- **Do:** Use thousand separators or abbreviations
- **Don't:** Long unformatted numbers
- **Code Example Good:** 1.2K or 1,234
- **Code Example Bad:** 1234567
- **Severity:** Low

### Result 4
- **Category:** Forms
- **Issue:** Submit Feedback
- **Platform:** All
- **Description:** Confirm form submission status
- **Do:** Show loading then success/error state
- **Don't:** No feedback after submit
- **Code Example Good:** Loading -> Success message
- **Code Example Bad:** Button click with no response
- **Severity:** High

### Result 5
- **Category:** Accessibility
- **Issue:** Form Labels
- **Platform:** All
- **Description:** Inputs must have associated labels
- **Do:** Use label with for attribute or wrap input
- **Don't:** Placeholder-only inputs
- **Code Example Good:** <label for='email'>
- **Code Example Bad:** placeholder='Email' only
- **Severity:** High

### Result 6
- **Category:** Forms
- **Issue:** Input Affordance
- **Platform:** All
- **Description:** Inputs should look interactive
- **Do:** Use distinct input styling
- **Don't:** Inputs that look like plain text
- **Code Example Good:** Border/background on inputs
- **Code Example Bad:** Borderless inputs
- **Severity:** Medium

