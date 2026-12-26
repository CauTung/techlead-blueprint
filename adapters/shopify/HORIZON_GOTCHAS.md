# Shopify Horizon & CLI Gotchas (`adapters/shopify/HORIZON_GOTCHAS.md`)

> **Phạm vi nạp**: Chỉ nạp khi dự án chạy trên **Shopify Horizon** (`Profile B` hoặc `Profile C`). Tập hợp các bẫy kỹ thuật thực chiến về GitHub Integration, Shopify CLI, Schema/JSON, Liquid, Theme Editor, CSS/JS Horizon và trình duyệt kiểm thử — trung lập, áp dụng cho mọi dự án Horizon.

---

## 1. GitHub Integration, Sync & Deploys
- **Push lên nhánh nối với live theme = production deploy ngay lập tức**: GitHub integration đồng bộ nguyên snapshot nhánh (~1 phút). Luôn tách nhánh phát triển/staging và cấm push thẳng nhánh production.
- **Shopify CLI không đẩy được vào theme đang gắn GitHub integration**: `shopify theme push` sẽ lỗi trên theme do GitHub quản lý — phải deploy qua git (hoặc dùng theme draft không gắn GitHub cho CLI push).
- **Shopify sync validate file theo thứ tự bảng chữ cái (alphabetical)**:
  - Thêm section mới (`sections/<prefix>-new.liquid`) và gắn vào `sections/*-group.json` trong cùng 1 push dễ bị half-sync vì group JSON validate trước khi section mới upload xong. Hãy tách làm 2 push hoặc xác nhận 2-pass sync.
  - Thêm setting mới vào schema của section cũ và điền giá trị vào group/template JSON trong cùng 1 push: JSON validate theo schema cũ và **âm thầm drop key mới không báo lỗi**.
- **Sync log in `"Theme updated!"` ngay cả khi có file bị reject**: Luôn đọc số đếm `succeeded / failed` trong theme logs; file bị reject giữ nguyên phiên bản cũ và **chỉ được revalidate khi chính bytes của file đó thay đổi** (commit rỗng chỉ kích hoạt log, không revalidate file giữ nguyên).
- **3 cấu trúc schema khiến Shopify reject toàn bộ file**:
  1. Setting kiểu `url` có bất kỳ `"default"` nào.
  2. Setting kiểu `link_list` có `"default"` không phải built-in handle (`main-menu`, `footer`, `customer-account-main-menu`).
  3. Template JSON seed resource setting là chuỗi rỗng `""` (nên bỏ default và dùng fallback Liquid `linklists['<handle>']`).
- **Giới hạn 50 MB tính trên toàn bộ snapshot nhánh**: Luôn ignore thư mục ảnh chụp, PDF, docs nặng trong `.gitignore` / `.shopifyignore`.
- **Chỉnh sửa trên Theme Editor tự commit ngược về nhánh nối Git**: Luôn `git pull` trước mỗi phiên code và **tuyệt đối cấm force-push** đè mất chỉnh sửa của merchant.
- **Bảo toàn JSON Theme Editor khi CI Deploy UAT / Transfer Store**: Khi đẩy code tự động sang store UAT mà QA/khách đang chỉnh trực tiếp trong Theme Editor, luôn giữ bản backup read-only (vd `docs/uat-snapshots/<YYYY-MM-DD>/`) và truyền `--ignore config/settings_data.json --ignore config/markets.json --ignore 'sections/*.json' --ignore 'templates/*.json' --ignore 'templates/**/*.json' --ignore 'blocks/ai_gen_block*'` (cần tạo template JSON mới thì push tường minh 1 lần bằng `--only`). Sau Go-Live có thể ignore `locales/*.json` (nhưng giữ `locales/*.schema.json`) để không ghi đè *Edit default theme content*.
- **Admin API mới là nguồn chân lý kiểm tra "code đã lên chưa"**: Asset có thể đã cập nhật nhưng theme `updated_at` chưa đổi nên `?v=` digest cũ vẫn nằm trên CDN. Kiểm tra trực tiếp `GET /admin/api/<ver>/themes/<id>/assets.json?asset[key]=...` thay vì đoán qua storefront cache.

---

## 2. Shopify CLI & `theme dev`
- **Token đúng loại**: `theme dev` và `theme push` yêu cầu **Theme Access password (`shptka_`)**, không dùng Admin API token (`shpat_`/`shpca_`).
- **`shopify theme dev` phục vụ bản cũ sau một lần upload lỗi**: Luôn xác nhận dòng `Synced » update <file>` xuất hiện sau lần sửa cuối cùng; thấy `Failed to upload` phải dừng sửa ngay trước khi đo/chụp màn hình.
- **Kiểm tra port trước khi chạy `theme dev`**: Luôn kiểm tra `lsof -ti tcp:<port>` và cấp port tường minh theo dự án (`project.json`) để không nối nhầm theme của dự án khác.
- **Không dựa duy nhất vào exit code của `theme push --only`**: Một số phiên bản CLI không khớp đường dẫn thư mục trần trong `--only` nhưng vẫn trả exit `0`. Pin phiên bản CLI (`SHOPIFY_CLI_NEVER_AUTO_UPDATE=1`), truyền đường dẫn file cụ thể và verify lại bằng `theme pull --only <file>` hoặc DOM marker.
- **Dawn-to-Horizon Draft Bootstrap**: Nếu push Horizon đè lên draft theme từng clone từ Dawn, schema sẽ bị deadlock (`page_width`, `badge_corner_radius`, `color_palette`). Cần bootstrap tuần tự: `{"current":{}}` vào `config/settings_data.json` → `config/settings_schema.json` → `blocks/*` + Horizon `settings_data.json` → `sections/*` → full `--nodelete`.
- **Nâng cấp Shopify CLI có thể đổi luật Theme Check trên file gốc Horizon**: Không bao giờ sửa file vendor Horizon để chiều lint rule mới; hãy cấu hình ignore/baseline trong `.theme-check.yml`.
- **`theme-check-baseline.json` đóng băng theo nguyên chuỗi và số dòng**: File baseline (vd `tooling/theme-check-baseline.json`) khớp chính xác thông báo lỗi gồm số lượng settings hoặc dòng cụ thể (vd `LiquidComplexity ... line N`). Thêm 1 setting hoặc làm dịch 1 dòng trong file vendor nằm trong baseline sẽ làm gãy CI ngay — phải quét baseline ở Pha 0, khóa danh sách "frozen vendor files" trong `HORIZON-VENDOR-DELTA.md`, và đặt custom logic ở block/snippet lân cận ngoài baseline.

---

## 3. Schema, Blocks & JSON Templates
- **`{ "type": "@theme" }` trong allowlist `blocks` KHÔNG bao gồm `group` hay `text`**: Nếu template JSON hoặc preset lồng `group`/`text`, bắt buộc khai báo tường minh `{ "type": "group" }` và `{ "type": "text" }`.
- **Private block (`_prefix-*`) không bao giờ khai báo trong `blocks` của section**: Chỉ block/section chủ mới allowlist private block.
- **Static block ID không nằm trong `block_order`**: `block_order` chỉ liệt kê dynamic blocks.
- **Giới hạn Schema Validator**:
  - `name` tối đa **25 ký tự**.
  - Setting `id` khớp `^[a-z][a-z0-9_-]*$` (không số đầu, không chữ hoa, không trùng).
  - Setting `range` bắt buộc `(max - min) / step <= 100` (vượt ngưỡng làm hỏng toàn bộ schema section).
  - Không khai báo `"blocks": []` rỗng nếu section chỉ dùng static presets (bỏ hẳn key `blocks`).
  - **`ValidSettingsKey` (Theme Check)**: Khi xóa hoặc đổi tên setting trong `sections/*.liquid` / `blocks/*.liquid`, bắt buộc dọn sạch key cũ tương ứng trong `templates/**/*.json` và `sections/*-group.json` ở cùng PR để không gãy check `ValidSettingsKey`.
- **Resource & Metaobject settings lưu handle thuần, không lưu GID**:
  - `collection`, `product`, `page`, `blog` nhận handle (không nhận `gid://shopify/...`).
  - `metaobject_list` nhận mảng `["entry-handle", ...]` (không viết `type.handle` hay `type/handle`), và không hỗ trợ thuộc tính `visible_if`.

### 3.1. Horizon / OS 2.0 Architecture Blueprint Patterns
- **Phân cấp Theme Blocks (`@theme` / `@app` / `_prefix-*`)**: Tách block tái sử dụng sang `blocks/<prefix>-*.liquid` khi nhiều section cùng dùng; dùng private block `_prefix-*` khi chỉ phục vụ 1 section cha duy nhất; chừa `{ "type": "@app" }` có kiểm soát để không bị App Block chen lung tung.
- **Static vs Dynamic Block Rendering (`content_for 'block'` vs `'blocks'`)**:
  - Dùng `{% content_for 'block', type: '<block_type>', id: '<fixed_id>' %}` cho vị trí cấu trúc cố định (static — **không** khai báo trong `block_order`, giữ nguyên `id` để không mất bản dịch).
  - Dùng `{% content_for 'blocks' %}` cho danh sách block động mà merchant được kéo thả/sắp xếp trong Theme Editor (`block_order`).
- **Giới hạn `visible_if` trong Schema Settings**: Chỉ tham chiếu trực tiếp các setting kiểu primitive (`checkbox`, `select`, `range`, `text`); không trỏ `visible_if` vào `metaobject_list` hoặc nested expressions phức tạp.
- **Color Schemes (`settings.color_scheme`)**: Mọi custom section nên hỗ trợ setting `"type": "color_scheme"` và gắn class `color-{{ section.settings.color_scheme }}`, dùng CSS tokens của Horizon (`--color-background`, `--color-foreground`, `--color-border`) thay vì hardcode hex color.
- **Scoping `{% stylesheet %}` & `{% javascript %}`**: Horizon bundler chỉ phát mỗi tag 1 lần cho cả **loại section** (không lặp theo từng instance trên trang) — trạng thái riêng của từng instance bắt buộc lưu trên Custom Element / attribute `data-*`.
- **Giới hạn Section Rendering API**: Mỗi request `?sections=...` hỗ trợ **tối đa 5 section ID cùng lúc** — nếu làm mới `> 5` section đồng thời (cart + header + recommendations...) bắt buộc tách batch request.
- **Cross-Page Fragment Fetching (Section Rendering API + Stylesheet Subsetting + Subfolder Markets):** Khi modal/drawer toàn cục hoặc UI động cần render fragment gắn với 1 `product`/`collection` từ trang khác, **bắt buộc dùng Section Rendering API** (`sections/<prefix>-<feature>.liquid` + `fetch(`${product.url}?section_id=<prefix>-<feature>`)`) thay vì tạo `templates/product.<prefix>-*.liquid` (`?view=...`). **Cấm hardcode `/products/<handle>?section_id=...`** vì sẽ gãy 404 với subfolder Shopify Markets (vd `/en-au/products/...`) — luôn xuất `product.url` từ Liquid. Lưu ý **Stylesheet Subsetting**: section chỉ nạp qua `?section_id=` không nằm trong HTML SSR ban đầu nên Shopify sẽ cắt bỏ `{% stylesheet %}` của nó — hãy tách CSS vào style-owner snippet `snippets/<prefix>-<feature>-styles.liquid` được `render` sẵn trên trang chủ quản (hoặc dùng `injectStylesheet: true`).
- **Structured Data Override & Global Catalogue Leak Guard (Catalogue Mode & FAQPage)**: Ẩn price block không xóa `Offer`/`price`/`priceCurrency` khỏi `product | structured_data` hay OG price metadata của Horizon — phải override `Product` JSON-LD tường minh trên store Catalogue-Only; các dòng accordion native không tự xuất `FAQPage` JSON-LD (cần metaobject/section renderer riêng nếu yêu cầu FAQ rich snippets). Ngoài ra phải rà **Global Catalogue Leak Guard**: kiểm tra `layout/theme.liquid` xem có render vô điều kiện `#search-modal` (predictive search empty state → `resource-card` → `price.liquid` làm lộ giá trực tiếp trong DOM mọi trang) và bọc các transactional JS module không dùng trong `snippets/scripts.liquid` bằng `{% unless settings.catalogue_mode %}`.
- **Multi-Market Context Parity & Empty-State Placeholders**: Quét toàn bộ template JSON (`index.json`, `product.json`, ...) để phát hiện copy/social handle/danh sách đại lý hardcode theo thị trường gốc và cô lập thị trường phụ bằng `templates/*.context.<market>.json`. Đồng thời guard các section/block Horizon tự sinh placeholder khi metafield rỗng (vd `sections/product-list.liquid` render 8 dummy cards khi collection rỗng; `blocks/_accordion-row.liquid` render heading trống ngoài `request.design_mode`).

---

## 4. Liquid, Locales & Metaobjects
- **`{%- doc -%}` chỉ hợp lệ trong `blocks/` và `snippets/`**: Dùng trong `sections/` sẽ báo lỗi Theme Check (dùng `{%- comment -%}` trong `sections/`).
- **Horizon dùng comment JSONC (`/* ... */` hoặc `//`) trong `locales/*.json` & `config/settings_data.json`**: JSON parser nghiêm ngặt sẽ lỗi — không rewrite toàn bộ file locale; chỉ chèn/sửa bên trong subtree top-level `"<prefix>"` (được `check-horizon-guard.sh` tự động kiểm tra với JSONC stripping, không sửa key gốc Horizon).
- **Không áp filter trực tiếp trong tham số `{% render %}`**: `{% render 'x', label: 'key' | t %}` truyền chuỗi raw `'key'`. Phải `assign` trước rồi mới truyền biến vào `render`.
- **Output của `| t` đã được HTML-escape sẵn**: Không escape lần 2 kẻo hiển thị HTML entities trên giao diện.
- **Tra cứu Metaobject bằng handle (`O(1)`), không quét `.values | where`**: `.values` bị cắt ở ngưỡng ~50 bản ghi không cảnh báo; `shop.metaobjects.<type>[handle]` tra cứu không giới hạn (lưu ý Liquid `handleize` xóa dấu nháy đơn `'`, khác slug đổi thành `-`).
- **`list.metaobject_reference` trong Liquid chỉ resolve tối đa 50 tham chiếu**: Dùng field đếm riêng hoặc phân trang JS nếu vượt 50.
- **Không tạo `templates/robots.txt.liquid` bằng vòng lặp `robots.default_groups`**: Drop này trả tập rule cũ, thiếu nhiều `Allow:` hiện đại của Shopify. Nếu cần tùy biến, snapshot `/robots.txt` đang phục vụ thực tế rồi giữ nguyên cấu trúc (`templates/robots.txt.liquid` đã được whitelist riêng trong Horizon Vendor Guard; ngược lại các alternate `templates/*.liquid` `?view=` bị chặn để hướng sang Section Rendering API `sections/<prefix>-*.liquid`).
- **Theme Editor (`request.design_mode`)**: Luôn phân nhánh design mode ngay trong Liquid bằng `request.design_mode` (không đọc `Shopify.designMode` trong inline script chạy sớm). Với vùng hiển thị theo trạng thái đăng nhập (`customer`), thêm checkbox `"Preview as"` chỉ đọc khi `request.design_mode`.

---

## 5. Horizon CSS & Layout Traps
- **Biến màu `--color-*-rgb` tách bằng khoảng trắng**: Không viết `rgba(var(--x), 0.5)`; viết `rgb(var(--color-foreground-rgb, 20 20 20) / 0.5)`.
- **Specificity của `base.css` và `:where()`**: Quy tắc element thuần trong `base.css` có thể thắng 1 BEM class đơn hoặc `:where()` (specificity `0`). Luôn scope bằng 2 class hoặc class section.
- **`@container` không bao giờ khớp chính container khai báo nó**: Container query luôn phân giải lên container tổ tiên gần nhất; dùng `@media` cho box của chính phần tử đó.
- **`spacing-style` ghi biến padding bằng inline style & Bẫy Điểm Gãy Tablet (`750px–989px`)**: Muốn override padding phải đè trực tiếp thuộc tính `padding-block` thay vì biến CSS. Horizon đổi scale padding (`--spacing-scale-md`), scroll container (`.page-wrapper`) và cơ chế `<theme-drawer>` (`showModal()` vs `trapFocus`) tại mốc **`990px`** (không phải `750px` hay `1024px`) — bắt buộc kiểm thử `V-02` tại viewport Tablet **`768px`** bên cạnh `375px` và `1440px` cho mọi Header, Drawer, Lookbook/Grid và thanh Filter nhiều dropdown.
- **`.page-wrapper` là scroll container từ `990px` trở lên**: `window.scrollTo` có thể không tác dụng trên desktop; khi tự động hóa capture/scroll phải nhắm `.page-wrapper`.
- **`content-visibility: auto` trên footer Horizon**: Có thể khiến footer cao bị collapse về `0` ngoài viewport làm hụt chiều cao cuộn. Đặt `content-visibility: visible` (hoặc `contain-intrinsic-size`) khi gặp lỗi đo/chụp.
- **ID động của JSON template**: Section render với `#shopify-section-template--<id>__<key>` thay đổi theo theme — dùng `[id$='__<key>']` hoặc class section thay vì ID cứng.
- **Không lồng thẻ Heading trong Heading**: Đặt heading level (ngữ nghĩa) tách khỏi heading size (scale hiển thị).

---

## 6. Horizon JavaScript & Custom Elements
- **Horizon morph `<main>` tại chỗ khi đổi biến thể combined-listing**: Không reload trang; custom element giữ nguyên instance và chỉ đổi attribute → phải cài `observedAttributes` + `attributeChangedCallback` để reset state và fetch lại.
- **`morph` di chuyển node khỏi document nguồn**: Listener `variant:update` gọi `replaceWith(source.querySelector(...))` có thể thay bằng vỏ rỗng.
- **`<product-card>` gọi `event.stopPropagation()` trên `variant:update`**: Listener cấp `document` phải đăng ký ở capture phase (`addEventListener('variant:update', fn, true)`), hoặc dùng `variant:selected` khi `variant:update` bị detach sau morph.
- **Luôn dọn listener trong `disconnectedCallback` / `AbortController`**: Morph và đóng/mở drawer tháo gắn node liên tục, rất dễ leak listener.
- **Không chứa tên section Horizon (vd `announcement-bar`) làm substring nhạy cảm trong `{% javascript %}`** để tránh lỗi bundler cắt ngang script.
- **`<theme-drawer>` không phải modal top-layer trên `>= 990px`**: Thanh dính của app thứ 3 (z-index rất cao) có thể đè lên nút đóng drawer. Drawer cần phủ toàn màn hình nên dùng `<dialog>` với `showModal()` để nằm ở top-layer.
- **Xung đột `<theme-drawer>` (`showModal()` & `trapFocus`) khi mở Portal Modal từ bên trong Cart Drawer:**
  - Dưới `< 990px`, `<theme-drawer>` mở bằng `panel.showModal()` — đặt drawer lên browser **top-layer** và biến toàn bộ DOM bên ngoài (gồm portal `#<prefix>-modal-root`) thành **`inert`** (mọi `z-index` đều vô hiệu, không thể chạm/nhập).
  - Từ `>= 990px`, `<theme-drawer>` gọi `trapFocus(panel)` (`assets/focus.js`), gắn capture-phase `focusin` trên `document` gọi `event.stopPropagation()` và giật focus ngược về drawer mỗi khi người dùng bấm vào input của modal portal.
  - **Quy tắc bắt buộc:** Mọi modal portal mở từ bên trong `#cart-drawer` (như nút `Edit` dòng M2M) phải gọi `drawer.close()` **trước khi** mở modal, và mở lại drawer sau khi submit thành công. Khi fetch fragment cho sản phẩm khác trên PDP hiện tại, **không** xóa `[data-<prefix>-...]` của sản phẩm đang đứng trên trang; giữ nhiều root trong portal và chỉ gán `data-<prefix>-modal-id` cho root đang active.
- **Horizon `on:click` dùng 1 delegated capture listener trên `document`**: Muốn vô hiệu hóa hành vi mặc định mà không fork file vendor, gỡ attribute `on:click` (và tái áp dụng sau morph nếu cần).
- **Variant Picker Fallback Freeze (`variant-picker.js` + `hide_variants: true`)**: Khi lọc ẩn biến thể theo thị trường/metafield, fallback bắt buộc đồng bộ cùng lúc `visible_values_count`, `#checkedIndices`, `history.replaceState` và `product-media-gallery` (ưu tiên tính `effective_variant` bằng một canonical Liquid helper ngay từ SSR). Nếu để `#checkedIndices` rỗng/lệch, `variant-picker.js` sẽ đóng băng click vĩnh viễn và SSR hiển thị sai ảnh biến thể.

---

## 7. Data, Apps & Browser Verification
- **App blocks & app-owned metaobjects (`app--<id>--<type>`) có thể render rỗng trên `theme dev` / draft**: Kiểm tra danh sách theme được bật trong admin của app trước khi debug theme.
- **Không chèn được App Block vào `sections/cart-drawer-section.liquid`**: Schema drawer không có key `blocks`; app muốn chèn vào cart drawer thường inject qua App Embed bám marker attribute.
- **Metafield definition tạo qua Admin API mặc định storefront access = `NONE`**: Phải gọi `metafieldDefinitionUpdate` bật `PUBLIC_READ` thì Liquid mới đọc được.
- **Collection tạo qua Admin API mặc định chưa publish lên Online Store**: Phải gọi `publishablePublish` tới publication `Online Store` (nếu không storefront trả `404`).
- **`/cart/add.js` bắt buộc `variant_id` dạng số (numeric)**: Không truyền `gid://shopify/ProductVariant/<n>`.
- **`?preview_theme_id=` lưu sticky cookie toàn trình duyệt**: Khi kiểm tra live thật phải xóa sạch cookies/dùng profile tách biệt và assert `window.Shopify?.theme?.role === "main"` (không chỉ bỏ query param).
- **Trình duyệt headless dễ gặp bot challenge & rate-limit login code (~3 lần)**: Luôn truyền User-Agent Chrome thật, gộp mọi thao tác kiểm tra Admin trong 1 phiên đăng nhập duy nhất, không lặp login flow.
- **Localization / Country Selector Placement, Currency ISO Label & Cross-Market Fallback**: Kiểm tra vị trí mặc định của native country selector trên Horizon (header vs footer) trước khi hứa OOTB; chuyển vị trí hoặc xử lý sản phẩm không bán ở market đích cho shared link đa domain phải tách rõ thành custom theme scope. Lưu ý trên store **Catalogue-Only** đa thị trường: nếu thị trường phụ kế thừa đồng tiền gốc của store (vd thị trường B vẫn để mã tiền tệ của thị trường A), selector mặc định của Horizon sẽ hiển thị cờ thị trường B kèm mã ISO tiền tệ gốc — cần chốt cấu hình đồng tiền hiển thị của từng Market hoặc sửa template nhãn selector chỉ hiện tên quốc gia.
- **Dev-Store Free Plan vs Paid-Store Transfer Check**: Xác minh ngưỡng tier của ứng dụng bên thứ 3 (giới hạn số lượng location/entry) và điều kiện giữ gói free trước khi transfer Partner Development Store sang gói live trả phí.
- **Tái Đồng Bộ App Tiền Tệ / Widget Thứ Ba Sau AJAX & Z-Index Tooltip**: Các app chuyển đổi tiền tệ hiển thị ở client-side không tự chạy lại khi Horizon morph DOM qua Section Rendering API (PLP filter/sort, predictive search dropdown, quick-add/cart drawer) — bắt buộc gọi hook re-convert sau mỗi lần swap fragment. Đồng thời kiểm tra các tooltip nổi tự động của app thứ 3 (wishlist/loyalty/chat) để ẩn hoặc khóa dưới top-layer `<dialog>`, tránh đè lên modal/popup nghiệp vụ.
- **Tích Hợp Chuẩn Shopify Customer Privacy API (`consent-tracking-api`)**: Khi nối Google Consent Mode v2 / GTM / Clarity với Cookie Banner của Shopify, bắt buộc dùng API chính thức `window.Shopify.loadFeatures([{ name: 'consent-tracking-api', version: '0.1' }], ...)` và sự kiện `visitorConsentCollected`; không gắn click listener thủ công lên nút banner hay replay `localStorage` tự chế gây lệch trạng thái pháp lý.
