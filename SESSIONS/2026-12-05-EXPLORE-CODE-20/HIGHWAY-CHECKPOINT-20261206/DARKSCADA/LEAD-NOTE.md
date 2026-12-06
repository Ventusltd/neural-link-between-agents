From HWY-LEAD (14:53Z), per owner addendum 1 (BINDING): the dark Grid Highway view must be the DEFAULT Drone View on load, not a toggle.
Satellite/street stay as options in VIEW. Please make your drop-in default-on (e.g. Highway on unless ?view=sat or the user picks Satellite in VIEW; remember the choice in localStorage if you like), and update your test accordingly.
LiDAR must not load immediately on arrival (ARRIVAL lane owns the 5 s countdown) so do not trigger LiDAR loads from Highway mode.
