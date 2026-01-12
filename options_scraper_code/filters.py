def wheel_filter(df):
    return df[
        (df['type'] == 'put') &
        (df['delta'].between(-0.35, -0.20)) &
        (df['DTE'].between(20, 45)) &
        (df['OI'] > 100)
    ].sort_values('IV', ascending=False)
