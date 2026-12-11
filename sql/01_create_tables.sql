create table if not exists raw_api_responses(
    id BIGSERIAL primary key,
    symbol varchar(20) not null,
    fetched_at timestamptz not null default now(),
    source varchar(50) not null,
    payload jsonb not null
);

create table if not exists stock_prices(
    symbol varchar(20) not null,
    trade_date date not null,
    open_price numeric(18 , 6) not null,
    high_price numeric(18,6) not null,
    low_price numeric(18, 6) not null,
    close_price numeric(18,6) not null,
    volume bigint not null,
    ingested_at timestamptz not null default now(),

    primary key(symbol, trade_date),
    
    check(open_price >0),
    check(high_price >0),
    check(low_price >0),
    check(close_price >0),
    check(volume >= 0),
    check(high_price >= low_price),
    check(high_price >= open_price),
    check(high_price >= close_price),
    check(low_price <= open_price),
    check(low_price <= close_price)
);


create table if not exists daily_stock_metrics(
    symbol varchar(20) not null,
    trade_date date not null,
    close_price numeric(18,6) not null,
    daily_return_pct numeric(12,6),
    moving_avg_20 numeric(18,6),
    moving_avg_50 numeric(18,6),
    volume bigint not null,
    avg_volume_20 numeric(20,2),

    primary key (symbol,trade_date)
);