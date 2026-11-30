// Lichtbol-mast voor vlaggenhouder (Ø32 mm, 135 mm diep)
// PETG, Bambu Lab P1S. Kern: koperen buis Ø22 (schuin) + stalen buis Ø22 (horizontaal).
//
// Kies onderdeel via:  openscad -D 'part="B"' -o B.stl lichtbol_mast.scad
//   "A"        voetstuk (gaat in de houder)           1x
//   "B"        tussenstuk (schuin én horizontaal)     3x (of meer voor langere mast)
//   "D"        45°-bocht                               1x
//   "F"        eindkap: M6-oogbout in ruthex-inzetmoer 1x
// Snoer: klikgoot aan de onderkant, van de eindkap tot net boven de houder.
//   "assembly" overzicht (niet printen)
// STL's van A/B/D/F staan al in printoriëntatie.

part = "assembly";

/* ---------- maten (mm) ---------- */
OD        = 38;     // buitendiameter mast
OD_in     = 31.6;   // diameter van het stuk in de houder (gat = 32)
insert_len= 135;    // insteekdiepte in houder
bore      = 22.6;   // kanaal voor koper/staal Ø22 (bij krappe pasvorm: 22.8)
spig_od   = 30.6;   // insteekpen
sock_id   = 31.2;   // mof (pen + 0.6 speling)
jl        = 30;     // lengte pen / diepte mof
seg       = 220;    // lichaamslengte A en B (totaal met pen = 250)
pin       = 5.3;    // dwarsgat voor M5-bout
pin_pos   = 15;     // positie dwarsgat vanaf mof-opening / pen-voet
arm       = 70;     // armlengte bocht vanaf hoekpunt
bore_stop = 8;      // buizen stoppen 8 mm voor het hoekpunt
cap_body  = 55;     // lengte eindkap voorbij de mof
eye_pos   = 20;     // positie oogbout voorbij de mof
cap_bore  = 45;     // buis loopt nog 45 mm door in de kap
n_diag    = 2;      // aantal B-stukken in het schuine deel
n_hor     = 1;      // aantal B-stukken in het horizontale deel
cable_d   = 5;      // dikte snoer (meten!) — klikgoot aan de onderkant
exit_A    = 20;     // snoer komt eruit zoveel mm boven de kraag/houder

/* snoergoot: rond kanaal met smallere opening, snoer klik je er van buiten in */
gd   = cable_d + 0.4;            // kanaal
gsw  = cable_d * 0.8;            // opening (smaller dan snoer = klemt)
g_rc = bore/2 + 1.2 + gd/2;      // hart kanaal vanaf as
assert(g_rc + gd/2 + 0.8 <= OD/2, "snoer te dik voor deze OD: verhoog OD");

$fn = 96;
eps = 0.01;

/* ---------- hulpjes ---------- */
module pin_hole(z) translate([0,0,z]) rotate([90,0,0]) cylinder(d=pin, h=OD+4, center=true, $fn=32);

module spigot(z0) translate([0,0,z0]) {
    cylinder(d=spig_od, h=jl-1);
    translate([0,0,jl-1-eps]) cylinder(d1=spig_od, d2=spig_od-2, h=1);
}
module socket_cut() {
    translate([0,0,-1]) cylinder(d=sock_id, h=jl+1);
    translate([0,0,-eps]) cylinder(d1=sock_id+1.5, d2=sock_id, h=0.75); // tegen olifantsvoet
}

// goot langs lokale +X van z0 tot z1
module groove(z0, z1) {
    translate([g_rc,0,z0]) cylinder(d=gd, h=z1-z0, $fn=32);
    translate([g_rc,-gsw/2,z0]) cube([OD/2-g_rc+2, gsw, z1-z0]);
}
// schuine uitgang: kanaal loopt van (z_in, binnen) naar (z_out, buiten)
module groove_exit(z_in, z_out) {
    hull() {
        translate([g_rc,0,z_in]) sphere(d=gd, $fn=32);
        translate([OD/2+gd/2,0,z_out]) sphere(d=gd, $fn=32);
    }
    hull() { // opening ook over de uitgang: snoer overal inklikbaar, nergens rijgen
        translate([g_rc,-gsw/2,z_in]) cube([OD/2-g_rc+2, gsw, eps]);
        translate([OD/2,-gsw/2,z_out]) cube([2, gsw, eps]);
    }
}

/* ---------- A: voetstuk ---------- */
module part_A() difference() {
    union() {
        cylinder(d1=OD_in-2, d2=OD_in, h=1);
        translate([0,0,1-eps]) cylinder(d=OD_in, h=insert_len-1);
        translate([0,0,insert_len-eps]) cylinder(d=OD, h=seg-insert_len); // kraag = aanslag
        spigot(seg);
    }
    translate([0,0,-1]) cylinder(d=bore, h=seg+jl+2);
    pin_hole(seg+pin_pos);
    groove(insert_len+exit_A, seg+jl+1);
    groove_exit(insert_len+exit_A, insert_len+6);
}

/* ---------- B: tussenstuk ---------- */
module part_B() difference() {
    union() { cylinder(d=OD, h=seg); spigot(seg); }
    translate([0,0,-1]) cylinder(d=bore, h=seg+jl+2);
    socket_cut();
    pin_hole(pin_pos);
    pin_hole(seg+pin_pos);
    groove(-1, seg+jl+1);
}

/* ---------- D: 45°-bocht (gebruikscoördinaten, hoekpunt = oorsprong) ---------- */
th_diag = -135;   // arm naar beneden/muurzijde
th_hor  = 90;     // arm horizontaal naar buiten
module part_D_use() difference() {
    union() {
        sphere(d=OD);
        rotate([0,th_diag,0]) cylinder(d=OD, h=arm);
        rotate([0,th_hor,0]) { cylinder(d=OD, h=arm); spigot(arm); }
    }
    rotate([0,th_diag,0]) {
        translate([0,0,bore_stop]) cylinder(d=bore, h=arm);
        translate([0,0,arm]) mirror([0,0,1]) socket_cut();
        pin_hole(arm-pin_pos);
        mirror([1,0,0]) groove(g_rc*tan(22.5), arm+1);   // goot aan binnenbocht
    }
    rotate([0,th_hor,0]) {
        translate([0,0,bore_stop]) cylinder(d=bore, h=arm+jl+1);
        pin_hole(arm+pin_pos);
        groove(g_rc*tan(22.5), arm+jl+1);
    }
}
module part_D_print() {
    // schuine arm (mof) recht naar beneden op het bed, horizontale arm 45° omhoog: geen support nodig
    translate([0,0,arm]) rotate([0,-45,0]) part_D_use();
}

/* ---------- F: eindkap met M6-oogbout ---------- */
module part_F() difference() {
    union() {
        cylinder(d=OD, h=jl+cap_body);
        translate([0,0,jl+cap_body]) sphere(d=OD);
    }
    socket_cut();
    translate([0,0,-1]) cylinder(d=bore, h=jl+cap_bore+1);
    groove(-1, jl-4);                 // snoer komt er vlak voor de oogbout uit
    groove_exit(jl-4, jl+8);
    // oogbout: lokaal X = verticaal in gebruik; bovenop (-X) een ruthex M6-inzetmoer (gat Ø8,0)
    translate([0,0,jl+eye_pos]) rotate([0,90,0]) {
        cylinder(d=6.5, h=OD+4, center=true, $fn=32);
        translate([0,0,-OD/2-1]) cylinder(d=8.0, h=(OD-bore)/2+1, $fn=48);
    }
}

/* ---------- overzicht ---------- */
module assembly() {
    w = [cos(45),0,sin(45)];
    color("#222") {
        rotate([0,45,0]) part_A();
        for (i=[1:n_diag]) translate(w*seg*i) rotate([0,45,0]) part_B();
    }
    P = w*(seg*(n_diag+1) + arm);
    translate(P) {
        color("#333") part_D_use();
        color("#222") for (i=[0:n_hor-1]) translate([arm+i*seg,0,0]) rotate([0,90,0]) part_B();
        color("#333") translate([arm+n_hor*seg,0,0]) rotate([0,90,0]) part_F();
        // oogbout + bol (indicatief)
        ex = arm+n_hor*seg+jl+eye_pos;
        color("silver") translate([ex,0,-OD/2-14]) rotate([90,0,0]) rotate_extrude($fn=32) translate([9,0]) circle(3);
        color("gold", 0.35) translate([ex,0,-OD/2-60-250]) sphere(d=500, $fn=48);
    }
    // houder + muur (indicatief)
    color("gray") rotate([0,45,0]) translate([0,0,-5]) difference() { cylinder(d=42, h=insert_len); cylinder(d=32.2, h=insert_len+1); }
    color("#b08560", 0.6) translate([-60,-300,-400]) cube([20,600,1400]);
}

if      (part=="A") part_A();
else if (part=="B") part_B();
else if (part=="D") part_D_print();
else if (part=="F") part_F();
else assembly();
