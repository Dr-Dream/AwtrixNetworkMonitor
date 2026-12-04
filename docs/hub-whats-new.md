# What’s new in 0.35

- Press the TC002 knob to switch pages and turn it to browse hosts. Each manual change restarts the reading time and the knob hold timer. An expired hold lets the current entry finish before advancing to the next app. Turning on HOME or a page with fewer than two hosts leaves brightness and volume unchanged.

- Added **Host display** for NODES and ALERTS. Choose the full target (default), host and port, or host only.
- Added optional short names for TCP and HTTP targets. Write `[Gateway]router:22` or `[Web Status]https://example.com/health`. A short name takes precedence over **Host display** for that target.
- Enlarged the TCP and HTTP icons on NODES to 7 × 5 pixels. Turn off **Show NODES protocol icon** to give the label the full content width.
- Reduced the padding around the HOME icon to give the public IP three more columns.
- The ALERTS host label uses the full content width, and the left-aligned failure cross leaves more room for the reason.
- The NODES position indicator uses the failure color for the selected failing host and a dimmer shade for other failing hosts.

## What’s new in 0.34

- Added **Shared graph scale**, enabled by default. All TCP and HTTP response-history graphs now use a common successful minimum and maximum for bar heights and the green-to-orange gradient, making response times comparable across hosts. Failed checks remain red and do not affect the scale. Disable the setting to restore independent scaling per host.
- The shared scale follows retained history and updates when old samples expire. Public-IP requests are excluded.

## What’s new in 0.33

- Fixed a repeated rotation handoff that could skip the application following NetworkMonitor, especially with NODES disabled and no active failures. Completion now requests a transition only once and ignores late timer callbacks after leaving the screen.

## What’s new in 0.32

- Added bottom-row position indicators to **NODES and ALERTS**, enabled by default. The current item is white; other items are gray. NODES shows all hosts, while ALERTS shows only active failures. With just one item on a page, its indicator is hidden and the original graph height or text position is retained.
- Marks are distributed evenly across the available width, becoming one pixel per item at maximum capacity. Colors are configurable; disable **Show page indicators** to restore the previous layout.
- Added validation of the combined TCP + HTTP host count against the display width: up to 52 hosts on TC002 with or without an instance icon. When marks no longer fit beside the icon, the indicator extends beneath it across the full bottom row without resizing it. An oversized list displays **Host limit** and pauses checks instead of silently omitting hosts.
- Added relative green-to-orange response-history gradients: stable values remain green, small fluctuations receive a slight tint, and large increases turn orange. Failed checks remain red. Adjust **Full orange increase** and **Slow graph color**, or disable **Graph gradient** for solid bars.
- Refreshed the screenshots, animated demonstration and Hub cover with synthetic, privacy-safe device captures.
