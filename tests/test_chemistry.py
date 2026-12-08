import pytest
from backend.chemistry.mass_action import ReactionNetwork, simulate_mass_action


def test_first_order_conversion_preserves_total_concentration():
    network=ReactionNetwork(("A","B"),((-1.0,),(1.0,)),((1.0,),(0.0,)),(0.5,))
    result=simulate_mass_action(network,(1.0,0.0),duration_s=2.0,dt_s=0.001,sample_every=200)
    assert sum(result["concentrations_mol_l"][-1]) == pytest.approx(1.0,abs=1e-8)
    assert result["concentrations_mol_l"][-1][1] > 0


def test_mass_action_rejects_negative_concentration():
    network=ReactionNetwork(("A",),((-1.0,),),((1.0,),),(1.0,))
    with pytest.raises(ValueError):
        simulate_mass_action(network,(-0.1,),duration_s=1,dt_s=0.1)


def test_mass_action_rejects_incompatible_step_count():
    network=ReactionNetwork(("A",),((-1.0,),),((1.0,),),(1.0,))
    with pytest.raises(ValueError):
        simulate_mass_action(network,(1.0,),duration_s=1,dt_s=0.3)
