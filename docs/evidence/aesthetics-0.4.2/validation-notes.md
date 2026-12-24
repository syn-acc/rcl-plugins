The final native package and clean-install checks use the final packed file
whose hash is recorded in compatibility.json and install/install.json.

One package-test rerun after headless compatibility checks could not open a
Wine window. Restarting only the isolated modern-ui Wine prefix and running
all graphics checks in one fresh Xvfb session resolved the display setup; all
five package tests passed. No runtime budget or test assertion was relaxed.

The 32-case capture run uses the final executable and final runtime code/assets.
The package README received a menu-path wording correction during that run;
no executable, Lua, configuration, image, font or audio content changed. The
final package was subsequently revalidated and used for the seven-stage
copy/rescan/enable/restart/disable workflow.
