// The allowed, port and transport rows (layout/layout_rows.h) on the rover
// layouts: a layout that keeps every limit passes each row, and copies broken
// in memory, one thing at a time, fail the row that names it. On the two
// platforms of the rover lane the transport rows are per platform ("rack a",
// "rack b": envelope and mass) and one for the lane between them.

#include "layout/layout_rows.h"

#include <cstdlib>
#include <optional>
#include <string>
#include <vector>

#include <gtest/gtest.h>

#include "arm/arm_catalog.h"
#include "layout/layout.h"
#include "layout/layout_check.h"
#include "layout/layout_model.h"

namespace cell::layout {
namespace {

std::string Dir() {
  const char* dir = std::getenv("LAYOUT_DIR");
  return dir != nullptr ? dir : "rover_cell/layouts";
}

ModelPaths Paths() { return ModelPaths::FromEnvironment(); }

Layout Load(const std::string& name) {
  std::string error;
  const std::optional<Layout> layout =
      LoadLayout(Dir() + "/" + name + ".json", &error);
  EXPECT_TRUE(layout.has_value()) << error;
  return layout.value_or(Layout{});
}

// The chosen layout (rover_cell_v4 at this writing): two module arms, two
// pin arms and the bolt arm on platforms "a" and "b" and the lane's floor.
Layout Chosen() {
  std::string error;
  const std::optional<std::string> name = ReferenceLayout(VersionsPath(), &error);
  EXPECT_TRUE(name.has_value()) << error;
  return Load(name.value_or(""));
}

ArmUse& ArmOf(Layout& l, const std::string& name) {
  for (ArmUse& a : l.arms) {
    if (a.name == name) return a;
  }
  ADD_FAILURE() << "no arm " << name;
  return l.arms[0];
}

Port& PortOf(Layout& l, const std::string& name) {
  for (Port& p : l.ports) {
    if (p.name == name) return p;
  }
  ADD_FAILURE() << "no port " << name;
  return l.ports[0];
}

const CheckRow* Find(const std::vector<CheckRow>& rows,
                     const std::string& item) {
  for (const CheckRow& r : rows) {
    if (r.item == item) return &r;
  }
  return nullptr;
}

std::string Failures(const std::vector<CheckRow>& rows) {
  std::string out;
  for (const CheckRow& r : rows) {
    if (!r.pass) {
      out += r.check + " | " + r.item + " | " + std::to_string(r.figure) +
             " | " + r.detail + "\n";
    }
  }
  return out;
}

void ExpectFails(const std::vector<CheckRow>& rows, const std::string& item) {
  const CheckRow* r = Find(rows, item);
  ASSERT_NE(r, nullptr) << "no row " << item;
  EXPECT_FALSE(r->pass) << item << ": " << r->detail;
}

TEST(AllowedRows, ReferencePasses) {
  const Layout l = Chosen();
  const std::vector<CheckRow> rows = AllowedRows(l);
  EXPECT_TRUE(Failures(rows).empty()) << Failures(rows);
  // The module arm is the arm that takes and sets the modules: module_arm_a
  // (module_arm sets the rails).
  EXPECT_NE(Find(rows, "module arm module_arm_a"), nullptr);
  for (const char* item : {"module arms", "pin arms", "arms"}) {
    EXPECT_EQ(Find(rows, item), nullptr) << item;
  }
  for (const ArmUse& a : l.arms) {
    EXPECT_NE(Find(rows, "maker " + a.name), nullptr) << a.name;
  }
  EXPECT_NE(Find(rows, "pallet 0"), nullptr);
}

TEST(AllowedRows, FlatPalletFails) {
  Layout l = Chosen();
  l.pallets[0].stands = "flat";
  ExpectFails(AllowedRows(l), "pallet 0");
}

// An arm whose model the catalogue does not know fails its "module arm" row
// and its "maker" row, each saying so.
TEST(AllowedRows, ArmNotInTheCatalogueFails) {
  Layout l = Chosen();
  ArmOf(l, "module_arm_a").model = "irb_6700_200";
  const std::vector<CheckRow> rows = AllowedRows(l);
  ExpectFails(rows, "module arm module_arm_a");
  ExpectFails(rows, "maker module_arm_a");
  const CheckRow* r = Find(rows, "maker module_arm_a");
  EXPECT_NE(r->detail.find("not in the catalogue"), std::string::npos)
      << r->detail;
  for (const ArmUse& a : l.arms) {
    if (a.name == "module_arm_a") continue;
    const CheckRow* o = Find(rows, "maker " + a.name);
    ASSERT_NE(o, nullptr) << a.name;
    EXPECT_TRUE(o->pass) << o->detail;
  }
}

// The module arm may be of any maker: a UR10e passes its row by payload and
// reach.
TEST(AllowedRows, ModuleArmOfAnyMakerPasses) {
  Layout l = Chosen();
  ArmOf(l, "module_arm_a").model = "ur10e";
  const std::vector<CheckRow> rows = AllowedRows(l);
  const CheckRow* r = Find(rows, "module arm module_arm_a");
  ASSERT_NE(r, nullptr);
  EXPECT_TRUE(r->pass) << r->detail;
  EXPECT_EQ(r->figure, 12.5);
  EXPECT_EQ(r->limit, 210.0);
  EXPECT_NE(r->detail.find("Universal Robots"), std::string::npos)
      << r->detail;
}

// The payload and reach limits of the module arm stay those of the KR 210
// R2700-2, whatever the maker.
TEST(AllowedRows, ModuleArmLimitsArePayloadAndReach) {
  const ArmModel* kr210 = FindArmModel("kr210_r2700_2");
  ASSERT_NE(kr210, nullptr);
  EXPECT_TRUE(ModuleArmAllowed(*kr210));
  ArmModel other = *kr210;
  other.key = "other";
  other.maker = "Another Maker 1";
  EXPECT_TRUE(ModuleArmAllowed(other));
  other.payload_kg = 210.5;
  EXPECT_FALSE(ModuleArmAllowed(other));
  other.payload_kg = 210.0;
  other.reach_m = 2.702;
  EXPECT_FALSE(ModuleArmAllowed(other));
  other.reach_m = 2.701;
  EXPECT_TRUE(ModuleArmAllowed(other));
  for (const char* key : {"kr10_r1100_2", "kr20_r1810_2", "ur10e"}) {
    const ArmModel* m = FindArmModel(key);
    ASSERT_NE(m, nullptr) << key;
    EXPECT_TRUE(ModuleArmAllowed(*m)) << key;
  }
}

// Any maker (the owner withdrew the KUKA rule on 2026-12-02): the "maker" row
// of every arm the catalogue knows passes without a limit and shows the
// maker, on a layout of any name.
TEST(AllowedRows, ArmOfAnyMakerPasses) {
  const Layout chosen = Chosen();
  for (const std::string name : {chosen.name, std::string("a_new_layout")}) {
    for (const char* model : {"ur10e", "kr20_r1810_2"}) {
      Layout l = chosen;
      l.name = name;
      l.arms[1].model = model;
      const std::vector<CheckRow> rows = AllowedRows(l);
      const CheckRow* r = Find(rows, "maker " + l.arms[1].name);
      ASSERT_NE(r, nullptr);
      EXPECT_TRUE(r->pass) << name << ": " << r->detail;
      EXPECT_EQ(r->figure, 0.0);
      EXPECT_EQ(r->limit, 0.0);
      EXPECT_EQ(r->detail.find(FindArmModel(model)->maker), 0U) << r->detail;
      EXPECT_EQ(r->detail.find("KUKA (the owner"), std::string::npos)
          << r->detail;
    }
  }
}

// No committed layout fails a "maker" row. The eight rover layouts are
// committed.
TEST(AllowedRows, NoCommittedLayoutFailsForItsArmsMaker) {
  const std::vector<std::string> names = ListLayouts(Dir());
  ASSERT_GE(names.size(), 8U);
  for (const std::string& name : names) {
    const Layout l = Load(name);
    for (const CheckRow& r : AllowedRows(l)) {
      if (r.item.rfind("maker ", 0) != 0) continue;
      EXPECT_TRUE(r.pass) << name << ": " << r.item << ": " << r.detail;
    }
  }
}

// The port rows as the checker makes them (layout/layout_check.h, "Stages"):
// at the first stage, but the bay's way out from the last, where it leaves.
std::vector<CheckRow> Ports(const Layout& l) {
  std::vector<CheckRow> rows = PortRows(l, Paths());
  if (!l.staging) return rows;
  const std::vector<CheckRow> last =
      PortRows(AtStage(l, l.staging->stages.back()), Paths());
  for (CheckRow& r : rows) {
    if (r.item == "way bay_out in a zone") r = *Find(last, r.item);
  }
  return rows;
}

TEST(PortRows, ReferencePasses) {
  const std::vector<CheckRow> rows = Ports(Chosen());
  EXPECT_TRUE(Failures(rows).empty()) << Failures(rows);
  for (const char* item :
       {"tubes and bays are two ports", "frame tubes_in on the outline",
        "zone pin_magazines off the base", "zones modules and rails apart",
        "zones tubes_in and bays_out apart", "pallet 0 in a zone",
        "stock rails in a zone", "item pin_feeder in a zone",
        "way tube_in in a zone", "way bay_out in a zone",
        "stowed clear of zone bays_out"}) {
    EXPECT_NE(Find(rows, item), nullptr) << item;
  }
  EXPECT_EQ(Find(rows, "item pin_lane in a zone"), nullptr);
  // A thing on the ground shows its horizontal margin, not the ground's 0.
  const CheckRow* pallet = Find(rows, "pallet 0 in a zone");
  ASSERT_NE(pallet, nullptr);
  EXPECT_GT(pallet->figure, 0.0) << pallet->detail;
}

// The pallet moved along its zone's long side by more than half the zone.
TEST(PortRows, PalletHalfOutOfItsZone) {
  Layout l = Chosen();
  l.pallets[0].pos[1] += PortOf(l, "modules").zone.size[1];
  const std::vector<CheckRow> rows = PortRows(l, Paths());
  ExpectFails(rows, "pallet 0 in a zone");
  EXPECT_LT(Find(rows, "pallet 0 in a zone")->figure, 0.0);
}

TEST(PortRows, ZoneOverTheBase) {
  Layout l = Chosen();
  Port& p = PortOf(l, "pin_magazines");
  p.zone.pos[0] = -2.0;
  p.zone.pos[1] = 0.0;
  ExpectFails(PortRows(l, Paths()), "zone pin_magazines off the base");
}

TEST(PortRows, ZonesOverlapping) {
  Layout l = Chosen();
  PortOf(l, "rails").zone = PortOf(l, "modules").zone;
  ExpectFails(PortRows(l, Paths()), "zones modules and rails apart");
}

// Two zones made one, the share named by one port only.
TEST(PortRows, ShareNamedByOneOnly) {
  Layout l = Chosen();
  PortOf(l, "bays_out").zone = PortOf(l, "tubes_in").zone;
  PortOf(l, "tubes_in").shares_zone_with = "bays_out";
  PortOf(l, "bays_out").shares_zone_with = "";
  ExpectFails(PortRows(l, Paths()), "zones tubes_in and bays_out apart");
}

// The modules' frame stands on the platforms' -Y end; moved 0.1 m inward
// it is off the outline.
TEST(PortRows, FrameOffTheOutline) {
  Layout l = Chosen();
  // Off the outline whichever edge it is on (since task 227 the modules port
  // is on platform a's -X edge, along Y; before, at the -Y end, along X).
  PortOf(l, "modules").frame_pos[0] += 0.1;
  PortOf(l, "modules").frame_pos[1] += 0.1;
  ExpectFails(PortRows(l, Paths()), "frame modules on the outline");
}

TEST(PortRows, StockNamedByNoPort) {
  Layout l = Chosen();
  PortOf(l, "rails").hands_over.clear();
  const std::vector<CheckRow> rows = PortRows(l, Paths());
  ExpectFails(rows, "stock rails in a zone");
  EXPECT_EQ(Find(rows, "stock rails in a zone")->figure, -1.0);
}

TEST(PortRows, StockPickPointOutside) {
  Layout l = Chosen();
  for (Stock& s : l.stocks) {
    if (s.name == "rails") s.pick_pos[1] = 0.0;
  }
  ExpectFails(PortRows(l, Paths()), "stock rails in a zone");
}

// A zone over the platforms and the lane: the stowed cell is in it.
TEST(PortRows, StowedCellInAZone) {
  Layout l = Chosen();
  PortOf(l, "tubes_in").zone.pos[1] = 0.0;
  PortOf(l, "tubes_in").zone.size[0] = 12.0;
  ExpectFails(PortRows(l, Paths()), "stowed clear of zone tubes_in");
}

TEST(PortRows, AThingOnTheGroundMayTouchTheZoneFoot) {
  // The pin feeder stands on the ground; moving the zone's floor up to 0.1
  // m puts the feeder below the zone's underside, which fails.
  Layout l = Chosen();
  Port& p = PortOf(l, "pin_magazines");
  p.zone.pos[2] += 0.1;
  p.zone.size[2] -= 0.2;
  ExpectFails(PortRows(l, Paths()), "item pin_feeder in a zone");
}

TEST(PortRows, BaysPortRemoved) {
  Layout l = Chosen();
  std::vector<Port> kept;
  for (const Port& p : l.ports) {
    if (p.name != "bays_out") kept.push_back(p);
  }
  l.ports = kept;
  PortOf(l, "tubes_in").shares_zone_with = "";
  ExpectFails(PortRows(l, Paths()), "tubes and bays are two ports");
}

TEST(PortRows, WaysOutsideTheirZone) {
  Layout l = Chosen();
  for (const char* name : {"tubes_in", "bays_out"}) {
    Port& p = PortOf(l, name);
    p.zone.size[1] = 2.0;
    p.zone.pos[1] = p.zone.pos[1] > 0 ? 20.0 : -20.0;
  }
  const std::vector<CheckRow> rows = Ports(l);
  ExpectFails(rows, "way tube_in in a zone");
  ExpectFails(rows, "way bay_out in a zone");
}

TEST(PortRows, ThingNamedByTwoPorts) {
  Layout l = Chosen();
  PortOf(l, "rails").hands_over.push_back("pallet:0");
  const std::vector<CheckRow> rows = PortRows(l, Paths());
  ExpectFails(rows, "pallet 0 in a zone");
  EXPECT_EQ(Find(rows, "pallet 0 in a zone")->figure, -1.0);
}

TEST(PortRows, ZonesStackedOverTheSameGround) {
  Layout l = Chosen();
  Port& rails = PortOf(l, "rails");
  rails.zone.pos = PortOf(l, "modules").zone.pos;
  rails.zone.pos[2] += 5.0;
  ExpectFails(PortRows(l, Paths()), "zones modules and rails apart");
}

// The modules' zone mirrored through its frame, onto the platforms' side.
TEST(PortRows, FrameFacesAwayFromItsZone) {
  Layout l = Chosen();
  Port& p = PortOf(l, "modules");
  // The zone mirrored through the frame, whichever edge the frame is on.
  p.zone.pos[0] = 2.0 * p.frame_pos[0] - p.zone.pos[0];
  p.zone.pos[1] = 2.0 * p.frame_pos[1] - p.zone.pos[1];
  ExpectFails(PortRows(l, Paths()), "frame modules faces its zone");
}

TEST(PortRows, PortHandsOverWhatDoesNotCross) {
  Layout l = Chosen();
  PortOf(l, "modules").hands_over.push_back("stock:rails");
  PortOf(l, "tubes_in").hands_over = {"item:pin_feeder"};
  const std::vector<CheckRow> rows = PortRows(l, Paths());
  ExpectFails(rows, "port modules hands over what crosses");
  ExpectFails(rows, "port tubes_in hands over what crosses");
}

// ------------------------------------------------- transport, per platform

TEST(TransportRows, ReferencePasses) {
  const Layout l = Chosen();
  const std::vector<CheckRow> rows = FlatRackTransportRows(l, Paths());
  EXPECT_TRUE(Failures(rows).empty()) << Failures(rows);
  for (const char* item :
       {"stow track module_arm", "on the deck beam module_arm",
        "on the deck beam pin_arm_a", "on the deck arm pin_arm_a",
        "on the deck item pin_lane"}) {
    EXPECT_NE(Find(rows, item), nullptr) << item;
  }
  EXPECT_TRUE(Failures(AllowedRows(l)).empty()) << Failures(AllowedRows(l));
  const std::vector<CheckRow> ports = Ports(l);
  EXPECT_TRUE(Failures(ports).empty()) << Failures(ports);
}

TEST(TransportRows, NestLiftedOffTheLane) {
  Layout l = Chosen();
  for (Item& i : l.items) {
    if (i.name == "pin_lane") i.boxes[1].pos[2] += 0.05;
  }
  ExpectFails(FlatRackTransportRows(l, Paths()), "on the deck item pin_lane");
}

TEST(TransportRows, StowTrackOutside) {
  Layout l = Chosen();
  ArmOf(l, "module_arm").stow_track = 99.0;
  ExpectFails(FlatRackTransportRows(l, Paths()), "stow track module_arm");
}

TEST(TransportRows, BeamLifted) {
  Layout l = Chosen();
  ArmOf(l, "module_arm").track->beam.pos[2] += 0.05;
  const std::vector<CheckRow> rows = FlatRackTransportRows(l, Paths());
  ExpectFails(rows, "on the deck beam module_arm");
  ExpectFails(rows, "on the deck arm module_arm");
}

TEST(TransportRows, ArmNotOnItsCarriage) {
  Layout l = Chosen();
  ArmOf(l, "pin_arm_a").base_pos[2] += 0.05;
  ExpectFails(FlatRackTransportRows(l, Paths()), "on the deck arm pin_arm_a");
  l = Chosen();
  ArmOf(l, "pin_arm_a").track->carriage.pos[1] = 20.0;
  ExpectFails(FlatRackTransportRows(l, Paths()), "on the deck arm pin_arm_a");
  l = Chosen();
  ArmOf(l, "pin_arm_a").track.reset();
  ExpectFails(FlatRackTransportRows(l, Paths()), "on the deck arm pin_arm_a");
}

TEST(TransportRows, CarriageRunsOffTheBeamsEnd) {
  Layout l = Chosen();
  ArmOf(l, "pin_arm_a").track->hi += 3.0;
  const std::vector<CheckRow> rows = FlatRackTransportRows(l, Paths());
  ExpectFails(rows, "on the deck arm pin_arm_a");
  EXPECT_NE(Find(rows, "on the deck arm pin_arm_a")->detail.find("hi"),
            std::string::npos);
}

// Every registered rover layout (rover_cell_v1 to v4) passes every allowed,
// port and transport row.
TEST(RoverLayouts, TheRegisteredOnesPassEveryRow) {
  for (const char* name : {"rover_cell_v1", "rover_cell_v2", "rover_cell_v3",
                           "rover_cell_v4"}) {
    const Layout l = Load(name);
    std::vector<CheckRow> rows = AllowedRows(l);
    for (const CheckRow& r : Ports(l)) rows.push_back(r);
    for (const CheckRow& r : FlatRackTransportRows(l, Paths())) rows.push_back(r);
    EXPECT_GT(rows.size(), 30u) << name;
    EXPECT_TRUE(Failures(rows).empty()) << name << "\n" << Failures(rows);
  }
}

TEST(TransportRows, PerPlatformRowsInPlaceOfTheFortyFootOnes) {
  const std::vector<CheckRow> rows = FlatRackTransportRows(Chosen(), Paths());
  for (const char* item : {"rack a envelope", "rack b envelope", "rack a mass",
                           "rack b mass", "nothing spans the gap"}) {
    EXPECT_NE(Find(rows, item), nullptr) << item;
  }
  for (const char* item : {"stowed x", "stowed y", "stowed top",
                           "stowed bottom", "mass"}) {
    EXPECT_EQ(Find(rows, item), nullptr) << item;
  }
  EXPECT_DOUBLE_EQ(Find(rows, "rack a mass")->limit, 13608.0);
  EXPECT_DOUBLE_EQ(Find(rows, "rack b mass")->limit, 13608.0);
}

TEST(TransportRows, MassIsSplitByPlatform) {
  const Layout l = Chosen();
  double a = 0.0, b = 0.0, all = 0.0;
  for (const MassPart& p : TransportMassParts(l)) {
    EXPECT_TRUE(p.rack == "a" || p.rack == "b") << p.name;
    // Stocks inside are infed parts and are not in the row (layout/scorecard.md).
    if (p.component == "stocks inside") continue;
    (p.rack == "a" ? a : b) += p.mass_kg;
    all += p.mass_kg;
  }
  const std::vector<CheckRow> rows = FlatRackTransportRows(l, Paths());
  EXPECT_NEAR(Find(rows, "rack a mass")->figure, a, 1e-9);
  EXPECT_NEAR(Find(rows, "rack b mass")->figure, b, 1e-9);
  EXPECT_GT(a, 0.0);
  EXPECT_GT(b, 0.0);
  EXPECT_NEAR(a + b, all, 1e-9);
  // The module arm and its track are on platform b.
  EXPECT_GT(b, 2000.0);
  // A heavy item on platform a fails platform a's row only.
  Layout heavy = l;
  for (Item& i : heavy.items) {
    if (i.rack == "a") i.mass_kg = 20000.0;
  }
  const std::vector<CheckRow> h = FlatRackTransportRows(heavy, Paths());
  ExpectFails(h, "rack a mass");
  EXPECT_TRUE(Find(h, "rack b mass")->pass);
}

TEST(TransportRows, EnvelopeIsFromTheGroundWithAMarginOnEachSide) {
  const Layout chosen = Chosen();
  const std::vector<CheckRow> rows = FlatRackTransportRows(chosen, Paths());
  const CheckRow* a = Find(rows, "rack a envelope");
  ASSERT_NE(a, nullptr);
  EXPECT_GT(a->figure, 0.0) << a->detail;  // Not pinned at the deck.
  for (const char* word : {"across", "along", "top"}) {
    EXPECT_NE(a->detail.find(word), std::string::npos) << a->detail;
  }
  EXPECT_NE(Find(rows, "rack a above the deck"), nullptr);
  EXPECT_TRUE(Find(rows, "rack b above the deck")->pass);
  // The visual meshes of an arm count: the module arm's KR 210 and its beam
  // pushed to the lane's edge fail platform b's envelope and the lane's row.
  Layout l = chosen;
  ArmUse& arm = ArmOf(l, "module_arm");
  const double dx = l.two_flat_racks.gap_m / 2.0 - arm.track->beam.pos[0];
  arm.base_pos[0] += dx;
  arm.track->beam.pos[0] += dx;
  ExpectFails(FlatRackTransportRows(l, Paths()), "nothing spans the gap");
  EXPECT_TRUE(Find(FlatRackTransportRows(l, Paths()), "rack b envelope")->figure <
              Find(rows, "rack b envelope")->figure);
}

TEST(TransportRows, AThingOutsideItsPlatformsEnvelopeFails) {
  // Platform a's module arm and its beam moved 2 m past platform a's +Y end.
  Layout l = Chosen();
  ArmUse* arm = &ArmOf(l, "module_arm_a");
  arm->base_pos[1] += 2.0;
  arm->track->beam.pos[1] += 2.0;
  std::vector<CheckRow> rows = FlatRackTransportRows(l, Paths());
  ExpectFails(rows, "rack a envelope");
  EXPECT_NE(Find(rows, "rack a envelope")->detail.find("module_arm_a"), std::string::npos)
      << Find(rows, "rack a envelope")->detail;
  EXPECT_TRUE(Find(rows, "rack b envelope")->pass);
  // Taller than the envelope.
  l = Chosen();
  arm = &ArmOf(l, "module_arm_a");
  arm->track->beam.size[2] += 3.0;
  arm->track->beam.pos[2] += 1.5;
  rows = FlatRackTransportRows(l, Paths());
  ExpectFails(rows, "rack a envelope");
  // A thing of platform b standing over platform a fails platform b's row.
  l = Chosen();
  arm = &ArmOf(l, "module_arm");
  const double dx = -2.0 * arm->track->beam.pos[0];
  arm->track->beam.pos[0] += dx;
  arm->base_pos[0] += dx;
  rows = FlatRackTransportRows(l, Paths());
  ExpectFails(rows, "rack b envelope");
  ExpectFails(rows, "on the deck beam module_arm");
}

TEST(TransportRows, AThingOnTheWrongPlatformIsNotOnItsDeck) {
  Layout l = Chosen();
  ArmOf(l, "module_arm_a").rack = "b";  // Its beam is over platform a.
  const std::vector<CheckRow> rows = FlatRackTransportRows(l, Paths());
  ExpectFails(rows, "on the deck beam module_arm_a");
}

TEST(TransportRows, NothingSpansTheLane) {
  Layout l = Chosen();
  // Platform b's module arm beam stretched across the lane to platform a.
  ArmUse& arm = ArmOf(l, "module_arm");
  const double right = arm.track->beam.pos[0] + arm.track->beam.size[0] / 2.0;
  arm.track->beam.size[0] = right + l.two_flat_racks.gap_m;
  arm.track->beam.pos[0] = right - arm.track->beam.size[0] / 2.0;
  std::vector<CheckRow> rows = FlatRackTransportRows(l, Paths());
  ExpectFails(rows, "nothing spans the gap");
  EXPECT_LT(Find(rows, "nothing spans the gap")->figure, 0.0);
  EXPECT_NE(Find(rows, "nothing spans the gap")->detail.find("module_arm"),
            std::string::npos);
}

TEST(PortRows, PortsLieOnThePairsOutline) {
  Layout l = Chosen();
  // On platform a's own long side by the lane, not the pair's outline.
  PortOf(l, "modules").frame_pos[0] = -l.two_flat_racks.gap_m / 2.0;
  PortOf(l, "modules").frame_pos[1] = 0.0;
  ExpectFails(PortRows(l, Paths()), "frame modules on the outline");
  l = Chosen();
  PortOf(l, "tubes_in").frame_pos[1] = 3.5;  // Past the pair's +Y end.
  ExpectFails(PortRows(l, Paths()), "frame tubes_in on the outline");
}

// Two things stowed on one platform (layout/layout_stowed.h, run 131).
TEST(TransportRows, TwoThingsStowedIntoEachOtherFail) {
  // rover_cell_v2_ma2 as committed: its things on each platform stand apart.
  Layout l = Load("rover_cell_v2_ma2");
  std::vector<CheckRow> rows = FlatRackTransportRows(l, Paths());
  ASSERT_NE(Find(rows, "rack a stowed apart"), nullptr);
  EXPECT_TRUE(Find(rows, "rack a stowed apart")->pass) << Find(rows, "rack a stowed apart")->detail;
  EXPECT_TRUE(Find(rows, "rack b stowed apart")->pass) << Find(rows, "rack b stowed apart")->detail;
  EXPECT_GE(Find(rows, "rack a stowed apart")->figure, 0.0);
  // Run 125's case: the pin lane carried where rover_cell_v2 carried it
  // (x = -2.709), inside module_arm_a's beam (x -2.78 .. -1.92).
  for (Item& it : l.items) {
    if (it.name != "pin_lane") continue;
    ASSERT_TRUE(it.lane_floor.has_value());
    it.lane_floor->transit_shift_m[0] = -2.709 - it.boxes[0].pos[0];
  }
  rows = FlatRackTransportRows(l, Paths());
  ExpectFails(rows, "rack a stowed apart");
  const std::string& detail = Find(rows, "rack a stowed apart")->detail;
  EXPECT_NE(detail.find("item pin_lane"), std::string::npos) << detail;
  EXPECT_NE(detail.find("arm module_arm_a"), std::string::npos) << detail;
  EXPECT_LT(Find(rows, "rack a stowed apart")->figure, 0.0);
  EXPECT_TRUE(Find(rows, "rack b stowed apart")->pass);
  // On rover_cell_v1, which does not ask for the rows: pin_arm_b's beam and
  // base moved onto pin_arm_a's.
  l = Load("rover_cell_v1");
  ArmUse* a = nullptr;
  ArmUse* b = nullptr;
  for (ArmUse& arm : l.arms) {
    if (arm.name == "pin_arm_a") a = &arm;
    if (arm.name == "pin_arm_b") b = &arm;
  }
  ASSERT_TRUE(a != nullptr && b != nullptr && a->track && b->track);
  ASSERT_EQ(a->rack, b->rack);
  // Opt-in: without the field the rows are not made.
  EXPECT_EQ(Find(FlatRackTransportRows(l, Paths()), "rack a stowed apart"), nullptr);
  l.stowed_apart = true;
  EXPECT_TRUE(Find(FlatRackTransportRows(l, Paths()), "rack a stowed apart")->pass);
  for (int k = 0; k < 2; ++k) {
    const double d = a->track->beam.pos[k] - b->track->beam.pos[k];
    b->track->beam.pos[k] += d;
    b->base_pos[k] += d;
  }
  rows = FlatRackTransportRows(l, Paths());
  ExpectFails(rows, "rack a stowed apart");
  EXPECT_NE(Find(rows, "rack a stowed apart")->detail.find("arm pin_arm_b"), std::string::npos);
}

}  // namespace
}  // namespace cell::layout
