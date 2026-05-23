"""12 IOU equity universe + subsidiary mapping into HIFLD utility names.

CLAUDE.md s1.10 lock: 12 US IOU = PCG/EIX/SRE (CA-major) + AEP/NEE/D/SO/XEL/AEE/
DUK/DTE/PPL (non-CA fire-exposed + non-CA low-fire). Mapping into HIFLD
"Electric_Retail_Service_Territories_HIFLD" NAME field is many-to-one (one
parent ticker owns several subsidiary operating companies, each with its own
state-level service territory polygon). The subsidiary list below was
constructed against the live HIFLD feature catalog (157 INVESTOR OWNED rows,
queried 2026-05-23). Update SUBSIDIARY_VERSION when re-anchored.
"""

from __future__ import annotations

from dataclasses import dataclass

SUBSIDIARY_VERSION = "2026-05-23"


@dataclass(frozen=True)
class IouTier:
    """Tier classification per CLAUDE.md s1.11 Bonferroni cell construction."""

    label: str  # 'CA-major' | 'CA-other' | 'non-CA-fire-exposed' | 'non-CA-low'


CA_MAJOR = IouTier("CA-major")
CA_OTHER = IouTier("CA-other")  # reserved for relax scope (not populated by 12 IOU)
NON_CA_FIRE_EXPOSED = IouTier("non-CA-fire-exposed")
NON_CA_LOW = IouTier("non-CA-low")


@dataclass(frozen=True)
class IouFirm:
    ticker: str
    parent_name: str
    tier: IouTier
    primary_states: tuple[str, ...]
    hifld_subsidiary_names: tuple[str, ...]


IOU_UNIVERSE: tuple[IouFirm, ...] = (
    IouFirm(
        ticker="PCG",
        parent_name="PG&E Corporation",
        tier=CA_MAJOR,
        primary_states=("CA",),
        hifld_subsidiary_names=("PACIFIC GAS & ELECTRIC CO.",),
    ),
    IouFirm(
        ticker="EIX",
        parent_name="Edison International",
        tier=CA_MAJOR,
        primary_states=("CA",),
        hifld_subsidiary_names=("SOUTHERN CALIFORNIA EDISON CO",),
    ),
    IouFirm(
        ticker="SRE",
        parent_name="Sempra",
        tier=CA_MAJOR,
        primary_states=("CA",),
        hifld_subsidiary_names=("SAN DIEGO GAS & ELECTRIC CO",),
    ),
    IouFirm(
        ticker="AEP",
        parent_name="American Electric Power",
        tier=NON_CA_FIRE_EXPOSED,
        primary_states=("OH", "TX", "OK", "VA", "WV", "IN", "KY", "TN", "LA"),
        hifld_subsidiary_names=(
            "APPALACHIAN POWER CO",
            "AEP TEXAS NORTH COMPANY",
            "AEP TEXAS CENTRAL COMPANY",
            "INDIANA MICHIGAN POWER CO",
            "KENTUCKY POWER CO",
            "KINGSPORT POWER CO",
            "OHIO POWER CO",
            "PUBLIC SERVICE CO OF OKLAHOMA",
            "SOUTHWESTERN ELECTRIC POWER CO",
            "WHEELING POWER CO",
        ),
    ),
    IouFirm(
        ticker="NEE",
        parent_name="NextEra Energy",
        tier=NON_CA_FIRE_EXPOSED,
        primary_states=("FL",),
        hifld_subsidiary_names=("FLORIDA POWER & LIGHT CO",),
    ),
    IouFirm(
        ticker="D",
        parent_name="Dominion Energy",
        tier=NON_CA_FIRE_EXPOSED,
        primary_states=("VA", "SC", "NC"),
        hifld_subsidiary_names=(
            "VIRGINIA ELECTRIC & POWER CO",
            "DOMINION ENERGY SOUTH CAROLINA, INC",
        ),
    ),
    IouFirm(
        ticker="SO",
        parent_name="Southern Company",
        tier=NON_CA_FIRE_EXPOSED,
        primary_states=("AL", "GA", "MS"),
        hifld_subsidiary_names=(
            "ALABAMA POWER CO",
            "GEORGIA POWER CO",
            "MISSISSIPPI POWER CO",
        ),
    ),
    IouFirm(
        ticker="XEL",
        parent_name="Xcel Energy",
        tier=NON_CA_FIRE_EXPOSED,
        primary_states=("MN", "CO", "TX", "NM", "WI"),
        hifld_subsidiary_names=(
            "NORTHERN STATES POWER CO",
            "NORTHERN STATES POWER CO - MINNESOTA",
            "PUBLIC SERVICE CO OF COLORADO",
            "SOUTHWESTERN PUBLIC SERVICE CO",
        ),
    ),
    IouFirm(
        ticker="AEE",
        parent_name="Ameren",
        tier=NON_CA_LOW,
        primary_states=("MO", "IL"),
        hifld_subsidiary_names=(
            "UNION ELECTRIC CO - (MO)",
            "AMEREN ILLINOIS COMPANY",
        ),
    ),
    IouFirm(
        ticker="DUK",
        parent_name="Duke Energy",
        tier=NON_CA_FIRE_EXPOSED,
        primary_states=("NC", "SC", "FL", "IN", "OH", "KY"),
        hifld_subsidiary_names=(
            "DUKE ENERGY CAROLINAS, LLC",
            "DUKE ENERGY PROGRESS - (NC)",
            "DUKE ENERGY INDIANA, LLC",
            "DUKE ENERGY OHIO INC",
            "DUKE ENERGY KENTUCKY",
            "DUKE ENERGY FLORIDA, LLC",
        ),
    ),
    IouFirm(
        ticker="DTE",
        parent_name="DTE Energy",
        tier=NON_CA_LOW,
        primary_states=("MI",),
        hifld_subsidiary_names=("DTE ELECTRIC COMPANY",),
    ),
    IouFirm(
        ticker="PPL",
        parent_name="PPL Corporation",
        tier=NON_CA_FIRE_EXPOSED,
        primary_states=("PA", "KY"),
        hifld_subsidiary_names=(
            "PPL ELECTRIC UTILITIES CORP",
            "KENTUCKY UTILITIES CO",
            "LOUISVILLE GAS & ELECTRIC CO",
        ),
    ),
)


def all_subsidiary_names() -> list[str]:
    return [name for firm in IOU_UNIVERSE for name in firm.hifld_subsidiary_names]


def ticker_for_subsidiary(name: str) -> str | None:
    for firm in IOU_UNIVERSE:
        if name in firm.hifld_subsidiary_names:
            return firm.ticker
    return None


def firm_by_ticker(ticker: str) -> IouFirm:
    for firm in IOU_UNIVERSE:
        if firm.ticker == ticker:
            return firm
    raise KeyError(f"ticker {ticker!r} not in IOU universe (size={len(IOU_UNIVERSE)})")


def universe_summary() -> dict:
    return {
        "count": len(IOU_UNIVERSE),
        "subsidiary_count": sum(len(f.hifld_subsidiary_names) for f in IOU_UNIVERSE),
        "subsidiary_version": SUBSIDIARY_VERSION,
        "by_tier": {
            tier.label: [f.ticker for f in IOU_UNIVERSE if f.tier is tier]
            for tier in (CA_MAJOR, CA_OTHER, NON_CA_FIRE_EXPOSED, NON_CA_LOW)
        },
    }
