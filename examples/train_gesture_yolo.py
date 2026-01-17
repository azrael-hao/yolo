#!/usr/bin/env python
"""
YOLO手势识别模型训练脚本
基于预训练的YOLO11 Pose模型微调
"""
import argparse
import torch
from ultralytics import YOLO
from pathlib import Path
import yaml


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description='训练YOLO手势识别模型')
    
    # 数据参数
    parser.add_argument('--data', type=str, default='gesture_dataset/data.yaml',
                       help='数据集配置文件路径')
    
    # 模型参数
    parser.add_argument('--model', type=str, default='yolo11n-pose.pt',
                       choices=['yolo11n-pose.pt', 'yolo11s-pose.pt', 
                               'yolo11m-pose.pt', 'yolo11l-pose.pt', 
                               'yolo11x-pose.pt'],
                       help='预训练模型')
    
    # 训练参数
    parser.add_argument('--epochs', type=int, default=100,
                       help='训练轮数')
    parser.add_argument('--batch', type=int, default=16,
                       help='批次大小')
    parser.add_argument('--imgsz', type=int, default=640,
                       help='输入图像大小')
    
    # 优化器参数
    parser.add_argument('--optimizer', type=str, default='AdamW',
                       choices=['SGD', 'Adam', 'AdamW'],
                       help='优化器类型')
    parser.add_argument('--lr0', type=float, default=0.001,
                       help='初始学习率')
    parser.add_argument('--lrf', type=float, default=0.01,
                       help='最终学习率比例')
    
    # 其他参数
    parser.add_argument('--device', type=str, default='0',
                       help='GPU设备ID，或cpu')
    parser.add_argument('--workers', type=int, default=8,
                       help='数据加载线程数')
    parser.add_argument('--project', type=str, default='runs/gesture',
                       help='项目目录')
    parser.add_argument('--name', type=str, default='exp',
                       help='实验名称')
    parser.add_argument('--resume', type=str, default=None,
                       help='恢复训练的检查点路径')
    parser.add_argument('--pretrained', action='store_true', default=True,
                       help='使用预训练权重')
    
    return parser.parse_args()


def check_environment():
    """检查训练环境"""
    print("\n" + "="*60)
    print("环境检查")
    print("="*60)
    
    # PyTorch版本
    print(f"PyTorch版本: {torch.__version__}")
    
    # CUDA
    if torch.cuda.is_available():
        print(f"✅ CUDA可用")
        print(f"   CUDA版本: {torch.version.cuda}")
        print(f"   GPU数量: {torch.cuda.device_count()}")
        for i in range(torch.cuda.device_count()):
            print(f"   GPU {i}: {torch.cuda.get_device_name(i)}")
            mem_total = torch.cuda.get_device_properties(i).total_memory / 1024**3
            print(f"         显存: {mem_total:.1f} GB")
    else:
        print("⚠️  CUDA不可用，将使用CPU训练（速度会很慢）")
    
    print("="*60 + "\n")


def check_dataset(data_path):
    """检查数据集"""
    print("="*60)
    print("数据集检查")
    print("="*60)
    
    data_path = Path(data_path)
    
    if not data_path.exists():
        print(f"❌ 数据集配置文件不存在: {data_path}")
        print(f"\n请先准备数据集:")
        print(f"  python tools/prepare_dataset.py")
        return False
    
    # 读取配置
    with open(data_path, 'r', encoding='utf-8') as f:
        data_config = yaml.safe_load(f)
    
    print(f"✅ 数据集配置: {data_path}")
    print(f"   路径: {data_config.get('path', 'N/A')}")
    print(f"   类别数: {data_config.get('nc', 'N/A')}")
    print(f"   类别名称: {list(data_config.get('names', {}).values())}")
    
    # 检查图像目录
    dataset_root = Path(data_config.get('path', '.'))
    for split in ['train', 'val']:
        img_dir = dataset_root / data_config.get(split, f'images/{split}')
        if img_dir.exists():
            img_count = len(list(img_dir.glob('*.jpg')) + list(img_dir.glob('*.png')))
            print(f"   {split}集: {img_count} 张图像")
        else:
            print(f"   ⚠️  {split}集目录不存在: {img_dir}")
    
    print("="*60 + "\n")
    return True


def train_model(args):
    """训练模型"""
    print("="*60)
    print("开始训练")
    print("="*60)
    print(f"模型: {args.model}")
    print(f"数据集: {args.data}")
    print(f"训练轮数: {args.epochs}")
    print(f"批次大小: {args.batch}")
    print(f"图像大小: {args.imgsz}")
    print(f"优化器: {args.optimizer}")
    print(f"学习率: {args.lr0} -> {args.lr0 * args.lrf}")
    print(f"设备: {args.device}")
    print("="*60 + "\n")
    
    # 加载模型
    if args.resume:
        print(f"从检查点恢复训练: {args.resume}")
        model = YOLO(args.resume)
    else:
        print(f"加载预训练模型: {args.model}")
        model = YOLO(args.model)
    
    # 开始训练
    results = model.train(
        # 数据配置
        data=args.data,
        
        # 训练参数
        epochs=args.epochs,
        batch=args.batch,
        imgsz=args.imgsz,
        
        # 优化器
        optimizer=args.optimizer,
        lr0=args.lr0,
        lrf=args.lrf,
        momentum=0.937,
        weight_decay=0.0005,
        
        # 学习率调度
        cos_lr=True,
        warmup_epochs=3,
        warmup_momentum=0.8,
        warmup_bias_lr=0.1,
        
        # 数据增强
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        degrees=10,
        translate=0.1,
        scale=0.5,
        shear=0.0,
        perspective=0.0,
        flipud=0.0,
        fliplr=0.5,
        mosaic=1.0,
        mixup=0.0,
        copy_paste=0.0,
        
        # 训练设置
        patience=50,
        save=True,
        save_period=10,
        cache=False,
        device=args.device,
        workers=args.workers,
        project=args.project,
        name=args.name,
        exist_ok=False,
        pretrained=args.pretrained,
        verbose=True,
        seed=0,
        deterministic=True,
        single_cls=False,
        rect=False,
        
        # 验证设置
        val=True,
        split='val',
        save_json=False,
        save_hybrid=False,
        conf=None,
        iou=0.7,
        max_det=300,
        half=False,
        dnn=False,
        plots=True,
        
        # 其他
        resume=args.resume is not None,
        amp=True,
        fraction=1.0,
        profile=False,
        freeze=None,
        multi_scale=False,
        overlap_mask=True,
        mask_ratio=4,
        dropout=0.0,
        val_period=1,
    )
    
    return results


def print_results(results):
    """打印训练结果"""
    print("\n" + "="*60)
    print("训练完成！")
    print("="*60)
    
    # 获取保存目录
    save_dir = results.save_dir
    print(f"\n模型保存位置:")
    print(f"  最佳模型: {save_dir}/weights/best.pt")
    print(f"  最后模型: {save_dir}/weights/last.pt")
    
    print(f"\n训练结果:")
    print(f"  训练图表: {save_dir}/results.png")
    print(f"  混淆矩阵: {save_dir}/confusion_matrix.png")
    print(f"  训练日志: {save_dir}/results.csv")
    
    print(f"\n下一步:")
    print(f"  1. 查看训练曲线:")
    print(f"     tensorboard --logdir {save_dir}")
    print(f"  2. 评估模型:")
    print(f"     python examples/evaluate_model.py --model {save_dir}/weights/best.pt")
    print(f"  3. 实时测试:")
    print(f"     python examples/test_realtime.py --model {save_dir}/weights/best.pt")
    print(f"  4. 导出模型:")
    print(f"     python examples/export_model.py --model {save_dir}/weights/best.pt")
    
    print("="*60 + "\n")


def main():
    """主函数"""
    # 解析参数
    args = parse_args()
    
    # 打印标题
    print("\n" + "="*60)
    print("YOLO手势识别模型训练")
    print("="*60 + "\n")
    
    # 检查环境
    check_environment()
    
    # 检查数据集
    if not check_dataset(args.data):
        return
    
    # 确认开始训练
    print("准备开始训练...")
    print("按 Ctrl+C 可以随时中断训练\n")
    
    try:
        # 训练模型
        results = train_model(args)
        
        # 打印结果
        print_results(results)
        
    except KeyboardInterrupt:
        print("\n\n训练被用户中断")
        print("可以使用 --resume 参数恢复训练")
        
    except Exception as e:
        print(f"\n\n❌ 训练出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
