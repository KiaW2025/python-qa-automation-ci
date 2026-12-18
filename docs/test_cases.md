# Manual Test Cases & Automation Traceability

**Preconditions:** Start each case in a fresh browser session. Unless the case begins at login, sign in first using the standard account shown on the login page. The cart is initially empty. Record the actual result and status after you manually execute the case. The automated test identifier maps each case to its Python test.

| ID | Feature / type | Steps | Test data | Expected result | Priority | Automated test |
|---|---|---|---|---|---|---|
| TC001 | Login / Positive | 1. Open login page. 2. Enter valid credentials. 3. Click Login. | the standard account shown on the login page | Products page opens and inventory is visible. | High | test_tc001_valid_login |
| TC002 | Login / Negative | 1. Open login page. 2. Enter invalid credentials. 3. Click Login. | synthetic invalid credentials | Invalid-credentials error appears; login page remains. | High | test_login_rejected: TC002 |
| TC003 | Login / Validation | 1. Open login page. 2. Leave both fields blank. 3. Click Login. | Empty username/password | Username required error appears; no login. | High | test_login_rejected: TC003 |
| TC004 | Login / Negative | 1. Open login page. 2. Enter locked account credentials. 3. Click Login. | the locked account shown on the login page | Locked-account error displayed; access denied. | High | test_login_rejected: TC004 |
| TC005 | Products / Functional | 1. Sign in. 2. Review product names and prices. | Standard demo account | Product list is nonempty; products have unique names and positive prices. | High | test_tc005_product_list |
| TC006 | Sorting / Functional | 1. Sign in. 2. Choose Price (low to high). 3. Compare prices in order. | Demo product catalogue | Prices are ordered from lowest to highest. | Medium | test_tc006_sort_price_low_to_high |
| TC007 | Cart / Functional | 1. Sign in. 2. Add Backpack. 3. Open cart. | Sauce Labs Backpack | Cart count is 1 and Backpack appears. | High | test_tc007_add_to_cart |
| TC008 | Cart / Functional | 1. Add Backpack. 2. Open cart. 3. Remove item. | Sauce Labs Backpack | Cart contains no items and number badge disappears. | High | test_tc008_remove_from_cart |
| TC009 | Cart / Functional | 1. Add Backpack. 2. Add Bike Light. 3. Open cart. | Backpack and Bike Light | Badge shows 2; both correct items appear in cart. | High | test_tc009_add_multiple_products |
| TC010 | Checkout / End-to-end | 1. Add Backpack. 2. Open cart and Checkout. 3. Enter valid information. 4. Continue; review order and total. 5. Finish. | Test / Customer / 12345 | Correct product and total displayed on overview; order confirmation appears. | High | test_tc010_successful_checkout |
| TC011 | Checkout / Validation | 1. Add Backpack. 2. Open cart and Checkout. 3. Leave first name empty. 4. Fill last name and postal code. 5. Continue. | Empty / Customer / 12345 | First name required error appears; checkout information remains open. | High | test_tc011_checkout_missing_information |
| TC012 | Logout / Functional | 1. Sign in. 2. Open navigation menu. 3. Click Logout. | Standard demo account | User returns to login page. | High | test_tc012_logout |

## Manual execution record

Run date: __________ | Tester: __________ | Browser/version: __________ | Environment: __________

| Test ID | Actual result | Status (Pass / Fail / Blocked) | Evidence / defect ID |
|---|---|---|---|
| TC001 | Not recorded | Not run | — |
| TC002 | Not recorded | Not run | — |
| TC003 | Not recorded | Not run | — |
| TC004 | Not recorded | Not run | — |
| TC005 | Not recorded | Not run | — |
| TC006 | Not recorded | Not run | — |
| TC007 | Not recorded | Not run | — |
| TC008 | Not recorded | Not run | — |
| TC009 | Not recorded | Not run | — |
| TC010 | Not recorded | Not run | — |
| TC011 | Not recorded | Not run | — |
| TC012 | Not recorded | Not run | — |

The manual record is intentionally unfilled. Duplicate it for each manual Chrome test cycle. Automated execution results are produced by pytest and GitHub Actions.
