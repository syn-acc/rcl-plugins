# Aesthetics 0.4.0 executable evidence

See [validation and limits](../../aesthetics-0.4.0-validation.md).
These captures come from the actual Windows executable under Wine/Xvfb.
They are not mockups. Native font activation and plugin state are in each log.

- [Home, 800×600](home-small.png) and [1920×1080](home.png)
- [Settings and sound selector](settings.png), [display](display.png), [camera setup](camera.png)
- [Browser](browser.png) and [loading](browser-loading.png)
- [Camera gallery](cameras.png) and [wall gallery](walls.png)
- [Pause menu](pause.png), [applied elevated camera](camera-applied.png), [applied glass walls](wall-applied.png)
- [Gameplay](practice.png), [glass in gameplay](glass-game.png), [scoreboard](scoreboard.png)
- [Hover frames](motion.json), [first hover sample](motion-hover-05.png), [settled hover](motion-hover-50.png)
- [Scenario inputs and executable hashes](captures.json), [bounded source text comparison](source-text-comparison.json)
- [Native tests](native-tests.log), [packed lifecycle/runtime tests](package-tests.log), [native package checks](native-package-check.log), [catalogue checks](catalogue-tests.log)

The scoreboard was recaptured after its letter-spacing correction. The other
screens did not change in that correction. Software-rendering frame rates in
the logs are not measurements of physical Windows GPU performance.
