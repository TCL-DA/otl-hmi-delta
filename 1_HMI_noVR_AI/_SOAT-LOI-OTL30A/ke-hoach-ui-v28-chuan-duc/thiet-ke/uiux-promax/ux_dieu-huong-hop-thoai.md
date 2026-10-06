## UI Pro Max Search Results
**Domain:** ux | **Query:** navigation consistency modal dismiss error message loading
**Source:** ux-guidelines.csv | **Found:** 8 results

### Result 1
- **Category:** Accessibility
- **Issue:** Error Messages
- **Platform:** All
- **Description:** Error messages must be announced
- **Do:** Use aria-live or role=alert for errors
- **Don't:** Visual-only error indication
- **Code Example Good:** role='alert'
- **Code Example Bad:** Red border only
- **Severity:** High

### Result 2
- **Category:** Navigation
- **Issue:** Sticky Navigation
- **Platform:** Web
- **Description:** Fixed nav should not obscure content
- **Do:** Add padding-top to body equal to nav height
- **Don't:** Let nav overlap first section content
- **Code Example Good:** pt-20 (if nav is h-20)
- **Code Example Bad:** No padding compensation
- **Severity:** Medium

### Result 3
- **Category:** Feedback
- **Issue:** Error Recovery
- **Platform:** All
- **Description:** Help users recover from errors
- **Do:** Provide clear next steps
- **Don't:** Error without recovery path
- **Code Example Good:** Try again button + help link
- **Code Example Bad:** Error message only
- **Severity:** Medium

### Result 4
- **Category:** Forms
- **Issue:** Error Placement
- **Platform:** All
- **Description:** Errors should appear near the problem
- **Do:** Show error below related input
- **Don't:** Single error message at top of form
- **Code Example Good:** Error under each field
- **Code Example Bad:** All errors at form top
- **Severity:** Medium

### Result 5
- **Category:** Performance
- **Issue:** Lazy Loading
- **Platform:** All
- **Description:** Load content as needed
- **Do:** Lazy load below-fold images and content
- **Don't:** Load everything upfront
- **Code Example Good:** loading='lazy'
- **Code Example Bad:** All images eager load
- **Severity:** Medium

### Result 6
- **Category:** Interaction
- **Issue:** Error Feedback
- **Platform:** All
- **Description:** Users need to know when something fails
- **Do:** Show clear error messages near problem
- **Don't:** Silent failures with no feedback
- **Code Example Good:** Red border + error message
- **Code Example Bad:** No indication of error
- **Severity:** High

### Result 7
- **Category:** Animation
- **Issue:** Loading States
- **Platform:** All
- **Description:** Show feedback during async operations
- **Do:** Use skeleton screens or spinners
- **Don't:** Leave UI frozen with no feedback
- **Code Example Good:** animate-pulse skeleton
- **Code Example Bad:** Blank screen while loading
- **Severity:** High

### Result 8
- **Category:** Performance
- **Issue:** Font Loading
- **Platform:** Web
- **Description:** Web fonts can block rendering
- **Do:** Use font-display swap or optional
- **Don't:** Invisible text during font load
- **Code Example Good:** font-display: swap
- **Code Example Bad:** FOIT (Flash of Invisible Text)
- **Severity:** Medium

