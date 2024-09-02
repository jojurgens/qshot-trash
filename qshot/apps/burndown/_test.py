
TOTAL_SHOTCOUNT = 1000
TOTAL_FRAMECOUNT = 110000

# Define test data
DATA = {
  '2024-03-26': {'percent_done': 0.2208719135802469, 'shotcount_total': 3, 'shotcount_change': 3, 'framecount_change': 229, 'framecount_total': 229},
  '2024-04-05': {'percent_done': 0.33661265432098764, 'shotcount_total': 4, 'shotcount_change': 1, 'framecount_change': 120, 'framecount_total': 349},
  '2024-04-08': {'percent_done': 0.6684027777777778, 'shotcount_total': 5, 'shotcount_change': 1, 'framecount_change': 344, 'framecount_total': 693},
  '2024-04-20': {'percent_done': 0.8661265432098766, 'shotcount_total': 10, 'shotcount_change': 5, 'framecount_change': 205, 'framecount_total': 898},
  '2024-04-21': {'percent_done': 0.9432870370370371, 'shotcount_total': 18, 'shotcount_change': 8, 'framecount_change': 80, 'framecount_total': 978},
  '2024-04-24': {'percent_done': 1.0011574074074074, 'shotcount_total': 24, 'shotcount_change': 6, 'framecount_change': 60, 'framecount_total': 1038},
  '2024-04-26': {'percent_done': 1.3136574074074074, 'shotcount_total': 25, 'shotcount_change': 1, 'framecount_change': 324, 'framecount_total': 1362},
  '2024-05-08': {'percent_done': 1.726466049382716, 'shotcount_total': 30, 'shotcount_change': 5, 'framecount_change': 428, 'framecount_total': 1790},
  '2024-05-29': {'percent_done': 2.248263888888889, 'shotcount_total': 32, 'shotcount_change': 2, 'framecount_change': 541, 'framecount_total': 2331},
  '2024-06-03': {'percent_done': 2.303240740740741, 'shotcount_total': 33, 'shotcount_change': 1, 'framecount_change': 57, 'framecount_total': 2388},
  '2024-06-05': {'percent_done': 2.5270061728395063, 'shotcount_total': 36, 'shotcount_change': 3, 'framecount_change': 232, 'framecount_total': 2620},
  '2024-06-06': {'percent_done': 2.618634259259259, 'shotcount_total': 37, 'shotcount_change': 1, 'framecount_change': 95, 'framecount_total': 2715},
  '2024-06-07': {'percent_done': 2.808641975308642, 'shotcount_total': 39, 'shotcount_change': 2, 'framecount_change': 197, 'framecount_total': 2912},
  '2024-06-10': {'percent_done': 3.5561342592592595, 'shotcount_total': 44, 'shotcount_change': 5, 'framecount_change': 775, 'framecount_total': 3687},
  '2024-06-11': {'percent_done': 3.772183641975309, 'shotcount_total': 45, 'shotcount_change': 1, 'framecount_change': 224, 'framecount_total': 3911},
  '2024-06-14': {'percent_done': 3.8204089506172836, 'shotcount_total': 46, 'shotcount_change': 1, 'framecount_change': 50, 'framecount_total': 3961},
  '2024-06-17': {'percent_done': 4.232253086419753, 'shotcount_total': 50, 'shotcount_change': 4, 'framecount_change': 427, 'framecount_total': 4388},
  '2024-06-19': {'percent_done': 4.348958333333333, 'shotcount_total': 51, 'shotcount_change': 1, 'framecount_change': 121, 'framecount_total': 4509},
  '2024-06-20': {'percent_done': 4.45505401234568, 'shotcount_total': 52, 'shotcount_change': 1, 'framecount_change': 110, 'framecount_total': 4619},
  '2024-06-28': {'percent_done': 4.871720679012346, 'shotcount_total': 53, 'shotcount_change': 1, 'framecount_change': 432, 'framecount_total': 5051},
  '2024-07-01': {'percent_done': 5.0376157407407405, 'shotcount_total': 55, 'shotcount_change': 2, 'framecount_change': 172, 'framecount_total': 5223},
  '2024-07-08': {'percent_done': 9.381751543209877, 'shotcount_total': 103, 'shotcount_change': 48, 'framecount_change': 4504, 'framecount_total': 9727},
  '2024-07-09': {'percent_done': 9.797453703703704, 'shotcount_total': 110, 'shotcount_change': 7, 'framecount_change': 431, 'framecount_total': 10158},
  '2024-07-11': {'percent_done': 10.0414737654321, 'shotcount_total': 114, 'shotcount_change': 4, 'framecount_change': 253, 'framecount_total': 10411},
  '2024-07-12': {'percent_done': 10.11574074074074, 'shotcount_total': 116, 'shotcount_change': 2, 'framecount_change': 77, 'framecount_total': 10488},
  '2024-07-16': {'percent_done': 10.455246913580247, 'shotcount_total': 121, 'shotcount_change': 5, 'framecount_change': 352, 'framecount_total': 10840},
  '2024-07-18': {'percent_done': 10.759066358024691, 'shotcount_total': 123, 'shotcount_change': 2, 'framecount_change': 315, 'framecount_total': 11155},
  '2024-07-19': {'percent_done': 11.218171296296296, 'shotcount_total': 129, 'shotcount_change': 6, 'framecount_change': 476, 'framecount_total': 11631},
  '2024-07-21': {'percent_done': 11.760223765432098, 'shotcount_total': 132, 'shotcount_change': 3, 'framecount_change': 562, 'framecount_total': 12193},
  '2024-07-22': {'percent_done': 11.83449074074074, 'shotcount_total': 133, 'shotcount_change': 1, 'framecount_change': 77, 'framecount_total': 12270},
  '2024-07-23': {'percent_done': 11.996527777777779, 'shotcount_total': 134, 'shotcount_change': 1, 'framecount_change': 168, 'framecount_total': 12438},
  '2024-07-24': {'percent_done': 12.312885802469136, 'shotcount_total': 137, 'shotcount_change': 3, 'framecount_change': 328, 'framecount_total': 12766},
  '2024-07-25': {'percent_done': 12.358217592592592, 'shotcount_total': 138, 'shotcount_change': 1, 'framecount_change': 47, 'framecount_total': 12813},
  '2024-07-29': {'percent_done': 12.87326388888889, 'shotcount_total': 144, 'shotcount_change': 6, 'framecount_change': 534, 'framecount_total': 13347},
  '2024-07-30': {'percent_done': 13.147183641975307, 'shotcount_total': 149, 'shotcount_change': 5, 'framecount_change': 284, 'framecount_total': 13631},
  '2024-07-31': {'percent_done': 13.327546296296298, 'shotcount_total': 153, 'shotcount_change': 4, 'framecount_change': 187, 'framecount_total': 13818},
  '2024-08-01': {'percent_done': 13.822337962962964, 'shotcount_total': 159, 'shotcount_change': 6, 'framecount_change': 513, 'framecount_total': 14331},
  '2024-08-02': {'percent_done': 13.876350308641975, 'shotcount_total': 160, 'shotcount_change': 1, 'framecount_change': 56, 'framecount_total': 14387},
  '2024-08-05': {'percent_done': 14.591049382716047, 'shotcount_total': 173, 'shotcount_change': 13, 'framecount_change': 741, 'framecount_total': 15128},
  '2024-08-06': {'percent_done': 14.74440586419753, 'shotcount_total': 177, 'shotcount_change': 4, 'framecount_change': 159, 'framecount_total': 15287},
  '2024-08-07': {'percent_done': 15.230516975308642, 'shotcount_total': 183, 'shotcount_change': 6, 'framecount_change': 504, 'framecount_total': 15791},
  '2024-08-08': {'percent_done': 15.648148148148147, 'shotcount_total': 192, 'shotcount_change': 9, 'framecount_change': 433, 'framecount_total': 16224},
  '2024-08-09': {'percent_done': 16.19309413580247, 'shotcount_total': 200, 'shotcount_change': 8, 'framecount_change': 565, 'framecount_total': 16789},
  '2024-08-13': {'percent_done': 16.57986111111111, 'shotcount_total': 205, 'shotcount_change': 5, 'framecount_change': 401, 'framecount_total': 17190},
  '2024-08-14': {'percent_done': 16.91068672839506, 'shotcount_total': 211, 'shotcount_change': 6, 'framecount_change': 343, 'framecount_total': 17533},
  '2024-08-15': {'percent_done': 17.178819444444443, 'shotcount_total': 215, 'shotcount_change': 4, 'framecount_change': 278, 'framecount_total': 17811},
  '2024-08-16': {'percent_done': 17.89255401234568, 'shotcount_total': 221, 'shotcount_change': 6, 'framecount_change': 740, 'framecount_total': 18551},
  '2024-08-19': {'percent_done': 18.683449074074073, 'shotcount_total': 236, 'shotcount_change': 15, 'framecount_change': 820, 'framecount_total': 19371},
  '2024-08-20': {'percent_done': 20.375192901234566, 'shotcount_total': 259, 'shotcount_change': 23, 'framecount_change': 1754, 'framecount_total': 21125},
  '2024-08-21': {'percent_done': 21.60300925925926, 'shotcount_total': 270, 'shotcount_change': 11, 'framecount_change': 1273, 'framecount_total': 22398},
  '2024-08-22': {'percent_done': 22.373649691358025, 'shotcount_total': 280, 'shotcount_change': 10, 'framecount_change': 799, 'framecount_total': 23197},
  '2024-08-23': {'percent_done': 23.582175925925927, 'shotcount_total': 293, 'shotcount_change': 13, 'framecount_change': 1253, 'framecount_total': 24450},
  '2024-08-24': {'percent_done': 24.15509259259259, 'shotcount_total': 297, 'shotcount_change': 4, 'framecount_change': 594, 'framecount_total': 25044},
  '2024-08-26': {'percent_done': 26.385030864197528, 'shotcount_total': 320, 'shotcount_change': 23, 'framecount_change': 2312, 'framecount_total': 27356},
  '2024-08-27': {'percent_done': 26.629050925925924, 'shotcount_total': 325, 'shotcount_change': 5, 'framecount_change': 253, 'framecount_total': 27609},
  '2024-08-28': {'percent_done': 27.40740740740741, 'shotcount_total': 334, 'shotcount_change': 9, 'framecount_change': 807, 'framecount_total': 28416},
  '2024-08-29': {'percent_done': 28.111496913580247, 'shotcount_total': 342, 'shotcount_change': 8, 'framecount_change': 730, 'framecount_total': 29146},
  '2024-08-30': {'percent_done': 29.25154320987654, 'shotcount_total': 354, 'shotcount_change': 12, 'framecount_change': 1182, 'framecount_total': 30328},
}

MONTHLY = {
  '2024-03': {'framecount_change': 229, 'percent_change': 0.2208719135802469},
  '2024-04': {'framecount_change': 1133, 'percent_change': 1.0927854938271606},
  '2024-05': {'framecount_change': 969, 'percent_change': 0.9346064814814814},
  '2024-06': {'framecount_change': 2720, 'percent_change': 2.6234567901234565},
  '2024-07': {'framecount_change': 8767, 'percent_change': 8.455825617283951},
  '2024-08': {'framecount_change': 16510, 'percent_change': 15.923996913580247},
}

if __name__=='__main__':
    import qshot.apps.burndown.query as burnquery
    import qshot.apps.burndown.plotly_chart as chart

    plot = chart.StatusPlot(DATA, MONTHLY, burnquery.TOTAL_FRAMECOUNT)
    plot.show_plots(
        plot1=True, plot2=True, layout='horizontal'
    )
    plot.fig.show()