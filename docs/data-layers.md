# Data Layers & Lineage

Overview of data flow from external APIs through the `raw` staging layer into the Point-in-Time `core` star schema.

```mermaid
flowchart LR
    subgraph RAW["RAW Layer (append-only)"]
        subgraph FRED["FRED / ALFRED API"]
            r_fo[(raw.fred_observations)]
            r_fsm[(raw.fred_series_metadata)]
        end
        subgraph NBP["NBP Web API"]
            r_nbp[(raw.nbp_exchange_rates)]
        end
    end

    subgraph CORE["CORE Layer (Point-in-Time)"]
        d_src[(core.dim_sources)]
        d_ser[(core.dim_series)]
        d_cal[(core.dim_calendar)]
        f_obs[(core.fact_observations)]
    end

    r_fo --> f_obs
    r_fsm --> d_ser
    r_nbp --> f_obs
    r_nbp --> d_ser
    d_src --> d_ser
    d_ser --> f_obs
    d_cal --> f_obs
```
