Iceland's population fell by almost a fifth in two years after the Laki volcano erupted in 1783, from 49,800 at the start of 1784 to 40,400 at the start of 1786. The country had not reached 100,000 people until the start of 1926. By the start of 2026 it had 394,000. This dataset has the 1703 census and every year since 1735, with births, deaths and migration.

## What stands out

- **More than one in five people died in two years.** Fluorine-rich ash and acid rain from the eruption killed livestock across the country, and famine followed. About 11,000 people died in 1784 and 1785, some 8,000 more than normal, and only 1,700 babies were born ([Wieners and Hálfdanarson, 2024](https://nhess.copernicus.org/articles/24/2971/2024/)). Smallpox took the population down to 39,200 by the start of 1787, its lowest in this record.
- **Iceland had no more people in 1828 than in 1703.** It climbed back to its 1703 level from 1778 to 1780, before the famine, and has stayed above it only since 1829.
- **Between 1870 and 1914, 15,000 more people left than arrived.** Many went to North America. The country had 69,000 people in 1870.
- **One in five people is now an immigrant**: 77,000 at the start of 2026, up from 6,500 in 1998. Since 2012 migration has added nearly twice as many people as births minus deaths.

## Data

- `data/population.csv`: one row per year. Population on 1 January from 1703, births from 1838, deaths from 1841, net migration from 1801, immigration and emigration from 1961, plus birth, death and fertility rates.
- `data/quarterly.csv`: population, births, deaths and migration by quarter since the end of 2010.
- `data/immigrants.csv`: foreign citizens since 1950 and immigrants since 1995.
- `data/census.csv`: men and women counted in 22 censuses, 1703 to 2021.

## Caveats

- **Early yearly figures look calculated, not counted.** Before 1801 every yearly change equals births minus deaths, and net migration in the 1800s is often spread evenly over the years. Statistics Iceland's table does not say how they were made.
- **There are no figures for 1704 to 1734**, so the smallpox epidemic of 1707 to 1709 can't be measured here.
- **The method changed in 2011.** Statistics Iceland now leaves out people who are registered in Iceland but have moved away. That takes about 6,600 off the population at the start of 2011. The whole drop from 2010 comes from this change: without it the population would have grown slightly. On the old method the start of 2024 would have been 15,000 higher.
- **Births are live births to mothers living in Iceland.** Babies they had abroad have been included since 2009; before that they counted as immigrants.
- **Birth and death rates are our calculation**, per 1,000 people.

## Source and licence

Statistics Iceland (Hagstofa Íslands), [Population: key figures](https://px.hagstofa.is/pxen/pxweb/en/Ibuar/Ibuar__mannfjoldi__1_yfirlit__yfirlit_mannfjolda/MAN00000.px) and nine related tables, retrieved 23 December 2026. Licence: [CC BY 4.0](https://statice.is/publications/open-data-access/). Statistics Iceland is not responsible for our calculations.

See also [Finland](https://datahub.io/core/finland-population) and [Sweden](https://datahub.io/core/sweden-population), both since 1749.

## Upkeep

Updated quarterly. A job checks for new figures every month, tests them and publishes any change. The yearly population comes out in March, births and deaths in May and June.
