
import pandas as pd
import numpy as np
from itertools import product
from backtester import Backtester
from utils import logger
import argparse
import time
from tabulate import tabulate

def run_grid_search(data_path, combinations):
    results = []
    total = len(combinations)
    
    logger.info(f"开始深度网格搜索，总组合数: {total}")
    start_time = time.time()
    
    for i, combo in enumerate(combinations):
        # combo: (period, multi, threshold, tp, offset)
        params = {
            "period": int(combo[0]),
            "vol_multiplier": combo[1],
            "pct_threshold": combo[2],
            "fixed_tp": combo[3],
            "stop_offset": combo[4]
        }
        
        tester = Backtester(data_path=data_path, strategy_params=params)
        summary = tester.run(silent=True)
        
        # 过滤掉没有交易的组合
        if summary['total_trades'] == 0:
            continue
            
        res = {
            "period": params["period"],
            "multiplier": params["vol_multiplier"],
            "threshold": params["pct_threshold"],
            "tp": params["fixed_tp"],
            "offset": params["stop_offset"],
            **summary
        }
        results.append(res)
        
        if (i + 1) % 100 == 0:
            elapsed = time.time() - start_time
            msg = f"进度: {i+1}/{total} | 已耗时: {elapsed:.1f}s"
            logger.info(msg)
            
    df_results = pd.DataFrame(results)
    
    # 综合评分：ROI占60%，胜率占20%，盈亏比占20%
    if not df_results.empty:
        # 处理可能的 inf 盈亏比
        df_results['pf_score'] = df_results['profit_factor'].replace([np.inf, -np.inf], 10.0)
        df_results = df_results.sort_values(by="roi", ascending=False)
    
    end_time = time.time()
    logger.info(f"网格搜索完成! 总耗时: {end_time - start_time:.1f}s")
    
    return df_results

def main():
    parser = argparse.ArgumentParser(description="SOL 深度网格搜索最优化")
    parser.add_argument("--data", type=str, required=True, help="历史K线数据路径")
    parser.add_argument("--top", type=int, default=15, help="显示前N个最优解")
    args = parser.parse_args()
    
    # 定义搜索范围 (针对 SOL 特性优化)
    period_range = [150, 180, 200, 220]        # 均线周期
    multi_range = [4.0, 5.0, 6.0, 7.0]         # 成交量倍数
    threshold_range = [0.5, 0.8, 1.0, 1.2]     # 贴合距离
    tp_range = [1.2, 1.5, 1.8, 2.0]            # 止盈百分比
    offset_range = [0.4, 0.5, 0.6]             # 止损偏移
    
    # 构建所有组合
    combinations = list(product(period_range, multi_range, threshold_range, tp_range, offset_range))
    # 总计 4 * 4 * 4 * 4 * 3 = 768 个组合
    
    df = run_grid_search(args.data, combinations)
    
    if df.empty:
        print("未找到任何有交易的参数组合。")
        return

    # 打印前 N 个
    print("\n" + "="*100)
    print(f"Top {args.top} 最佳参数组合 (基于 ROI 降序)")
    print("="*100)
    
    # 格式化输出
    show_cols = ["period", "multiplier", "threshold", "tp", "offset", "roi", "win_rate", "total_trades", "profit_factor"]
    print(tabulate(df[show_cols].head(args.top), headers="keys", tablefmt="simple_outline", showindex=False))
    
    # 保存结果
    output_file = "grid_search_sol_best.csv"
    df.to_csv(output_file, index=False)
    print(f"\n所有结果已保存至: {output_file}")
    
    best = df.iloc[0]
    print("\n" + "*"*50)
    print("🏆 最优组合配置建议：")
    print(f"SMMA_PERIOD = {int(best['period'])}")
    print(f"VOL_MULTIPLIER = {best['multiplier']}")
    print(f"PCT_THRESHOLD = {best['threshold']}")
    print(f"FIXED_TP = {best['tp']}")
    print(f"STOP_OFFSET = {best['offset']}")
    print("*"*50)

if __name__ == "__main__":
    main()
