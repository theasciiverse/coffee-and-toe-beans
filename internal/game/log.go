package game

import "coffee-and-toe-beans/internal/session"

// logEvery is how many real seconds pass between snapshots in the session
// log (LOG_LEVEL=debug, see internal/session).
const logEvery = 0.5

var phaseNames = map[phase]string{
	phaseTitle: "title", phaseEntering: "entering", phaseCafe: "café",
	phaseLeaving: "leaving", phaseGone: "gone",
}

// logState writes a snapshot of the café to the session log now and then.
func (g *Game) logState(dt float64) {
	g.logIn -= dt
	if g.logIn > 0 {
		return
	}
	g.logIn = logEvery
	drink := ""
	if g.order != nil {
		drink = g.order.order.Drink
	}
	args := []any{"screen", g.screenName(), "clock", g.Now().Format("15:04"),
		"weather", g.wstate.Kind(), "drink", drink, "queue", len(g.queue)}
	for _, c := range g.cat.world.Cats {
		args = append(args, c.Def.ID, c.Spot()+"/"+c.Pose())
	}
	session.Debug("state", args...)
}

// screenName is what the player is looking at.
func (g *Game) screenName() string {
	switch {
	case g.settings != nil:
		return "settings"
	case g.pause != nil:
		return "menu"
	case g.jrnl != nil:
		return "journal"
	case g.menu != nil:
		return "drinks"
	case g.look != nil:
		return "look"
	case g.box != nil:
		return "talk"
	}
	return phaseNames[g.phase]
}
