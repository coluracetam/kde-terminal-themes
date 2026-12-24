// A top bar and a dock. Plasma uses this only if you ask for the theme's layout as well.
const bar = new Panel;
bar.location = "top";
bar.height = Math.round(gridUnit * 1.6);
bar.floating = false;
for (const name of ["kickoff", "appmenu", "panelspacer", "systemtray"]) {
    bar.addWidget("org.kde.plasma." + name);
}
const clock = bar.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("dateDisplayFormat", 1);  // The date beside the time, on one line,
clock.writeConfig("autoFontAndSize", false);  // in the size of the menus next to it.
clock.writeConfig("fontSize", 10);
clock.writeConfig("fontWeight", 500);

const dock = new Panel;
dock.location = "bottom";
dock.height = Math.round(gridUnit * 3.4);
dock.lengthMode = "fit";
dock.alignment = "center";
dock.floating = true;
dock.addWidget("org.kde.plasma.icontasks");

for (const desktop of desktopsForActivity(currentActivity())) {
    desktop.wallpaperPlugin = "org.kde.image";
}
