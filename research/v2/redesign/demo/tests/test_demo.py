from demo import core, other


def test_a_fills_cache():
    assert core.compute(1) == 2

def test_b_reuses_cache():
    assert core.compute(1) == 2

def test_c_pure():
    assert core.pure(1, 2) == 3

def test_d_parse_first():
    assert core.parse("a") == "A"

def test_e_parse_again():
    assert core.parse("a") == "A"

def test_f_build():
    assert core.build().endswith("index.txt")

def test_g_reads_build():
    assert core.read_output() == "page"

def test_h_register():
    core.Registry.register("x")

def test_i_registry_names():
    assert core.Registry.names() == ["item-x"]

def test_j_cache_via_other_module():
    assert other.summary() == 1

def test_k_unrelated():
    assert other.unrelated(3) == 2
