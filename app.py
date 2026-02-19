import pandas as pd
from dash import Dash, dcc, html, Input, Output
import plotly.express as px

# خواندن داده
df = pd.read_csv("air.csv")

# ساخت ستون تاریخ
df["date"] = pd.to_datetime(dict(year=df.year, month=df.month, day=df.day))

app = Dash(__name__)

app.layout = html.Div([

    html.Div([

        html.H1("داشبورد آلودگی هوای شهرستان ابرکوه",
                style={'text-align':'center'}),

        # فیلتر سال
        html.Div([
            html.Label("انتخاب سال"),
            dcc.Dropdown(
                options=[{"label": int(i), "value": int(i)} for i in df["year"].unique()],
                value=int(df["year"].unique()[0]),
                id="year_filter"
            )
        ], style={'width':'300px'}),

        html.Br(),

        # کارت ها
        html.Div([
            html.Div(id="avg_card"),
            html.Div(id="max_card"),
            html.Div(id="min_card"),
        ], style={'display':'flex','gap':'20px'}),

        html.Br(),

        dcc.Graph(id="line_chart"),
        dcc.Graph(id="bar_chart"),
        dcc.Graph(id="hist_chart"),

        html.Br(),

        html.H3("تحلیل خودکار داده‌ها"),

        html.Div(
            id="ai_text",
            style={
                'background':'#f5f5f5',
                'padding':'20px',
                'border-radius':'10px',
                'line-height':'2',
                'font-size':'18px'
            }
        )

    ], style={
        'width':'1100px',
        'margin':'auto'
    })

])


@app.callback(
    Output("line_chart","figure"),
    Output("bar_chart","figure"),
    Output("hist_chart","figure"),
    Output("avg_card","children"),
    Output("max_card","children"),
    Output("min_card","children"),
    Output("ai_text","children"),
    Input("year_filter","value")
)
def update_dashboard(year):

    dff = df[df["year"] == year]

    # نمودار روند
    fig1 = px.line(dff, x="date", y="pollution",
                   title="روند روزانه آلودگی هوا")

    # میانگین ماهانه
    month_avg_df = dff.groupby("month")["pollution"].mean().reset_index()

    fig2 = px.bar(month_avg_df, x="month", y="pollution",
                  title="میانگین آلودگی ماهانه")

    # توزیع
    fig3 = px.histogram(dff, x="pollution",
                        title="توزیع شاخص آلودگی")

    # آمار
    avg = round(dff["pollution"].mean(),2)
    max_val = dff["pollution"].max()
    min_val = dff["pollution"].min()

    worst_month = month_avg_df.loc[
        month_avg_df["pollution"].idxmax(), "month"
    ]

    # روند
    trend = "ثابت"
    if len(dff) > 1:
        if dff["pollution"].iloc[-1] > dff["pollution"].iloc[0]:
            trend = "افزایشی"
        else:
            trend = "کاهشی"

    # کارت ها
    avg_card = html.Div([
        html.H3("میانگین AQI"),
        html.H2(avg)
    ], style={
        'background':'#e8f0fe',
        'padding':'20px',
        'border-radius':'10px',
        'width':'30%',
        'text-align':'center'
    })

    max_card = html.Div([
        html.H3("بیشترین AQI"),
        html.H2(max_val)
    ], style={
        'background':'#ffe6e6',
        'padding':'20px',
        'border-radius':'10px',
        'width':'30%',
        'text-align':'center'
    })

    min_card = html.Div([
        html.H3("کمترین AQI"),
        html.H2(min_val)
    ], style={
        'background':'#e6ffe6',
        'padding':'20px',
        'border-radius':'10px',
        'width':'30%',
        'text-align':'center'
    })

    # تحلیل متنی
    analysis_text = (
        f"در سال انتخاب‌شده، میانگین شاخص آلودگی هوا برابر با {avg} بوده است و نشان‌دهنده وضعیت کلی کیفیت هوا در این بازه زمانی می‌باشد. "
        f"بیشترین مقدار ثبت‌شده {max_val} و کمترین مقدار {min_val} بوده که بیانگر نوسانات روزانه آلودگی است. "
        f"بر اساس میانگین ماهانه، ماه {worst_month} بیشترین میزان آلودگی را داشته است. "
        f"بررسی روند تغییرات نشان می‌دهد که روند کلی آلودگی در طول سال به صورت {trend} بوده است. "
        f"مدیریت منابع آلاینده و کنترل شرایط محیطی می‌تواند در بهبود کیفیت هوا مؤثر باشد."
    )


    return fig1, fig2, fig3, avg_card, max_card, min_card, analysis_text


app.run(debug=True)