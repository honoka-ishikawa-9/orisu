<p align="center">
  <img width="160" src="docs/readme_images/orisu.png" alt="orisu">
</p>

<h1 align="center">Orisu</h1>

<p align="center">1 生，跟踪 1,000 个主题，收藏 100,000 张专辑，标记 10,000 首喜爱歌曲。</p>

<p align="center">
  <a href="https://github.com/honoka-ishikawa-9/orisu/releases/latest">
    <img src="https://img.shields.io/github/v/release/honoka-ishikawa-9/orisu?color=brightgreen&label=Latest&style=for-the-badge" alt="Latest release">
  </a>
  <img src="https://img.shields.io/badge/Platform-Win%7CmacOS%7CLinux-333333?style=for-the-badge" alt="Platform">
  <img src="https://img.shields.io/badge/Python-3.15-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.15">
  <img src="https://img.shields.io/badge/Qt6-41CD52?style=for-the-badge&logo=qt&logoColor=white" alt="PySide6 / Qt6">
</p>


![](docs/readme_images/introduction.png)

## 安装

### Linux 和 macOS

在 Releases 下载对应平台的 `Orisu-Linux-*.7z` 或 `Orisu-macOS-*.7z`，用 7-Zip 解压后在程序目录运行 `./kanban`。CLI 工作台及其他工具可运行对应的 `./workbench`、`./health_check` 等程序。Linux/macOS 安装包由对应平台原生构建；macOS 包未签名，首次打开时按系统提示允许运行。Linux 可安装 `7zip`，macOS 可用 Homebrew 安装 `sevenzip`（`brew install sevenzip`）；macOS Finder 默认不直接支持 7z 解压。

Linux 图形界面需要可用的桌面环境及 Qt/X11 或 Wayland 运行库。Linux/macOS 的 7z 操作需要安装 `7z`/`7zz`，RAR 操作需要兼容 WinRAR 命令行参数的 RAR 程序；这些工具不包含在安装包中。PNG 压缩工具 `pngquant` 已随三平台安装包提供。Linux 下剪贴板抓取还需要系统剪贴板工具（如 `xclip`、`xsel` 或 `wl-clipboard`）。PostgreSQL 抓取功能需要安装 PostgreSQL，并在首次运行时按提示提供 `pg_ctl` 路径。Windows 仍可下载 `.7z` 安装包。

## 一、快速开始

1. 下载 `Orisu` 。 [Latest Releases](https://github.com/honoka-ishikawa-9/orisu/releases/latest)

2. 作为样例，下载 `元数据文件目录` 。 [ongaku-metadata.zip](https://github.com/honoka-ishikawa-9/orisu/releases/download/qucik-start-example/ongaku-metadata.zip)  
解压至，例如， `D:\ongaku-metadata` 。

3. 作为样例，下载 `音频文件目录` 。 [ongaku-resource.zip](https://github.com/honoka-ishikawa-9/orisu/releases/download/qucik-start-example/ongaku-resource.zip)  
解压至，例如， `D:\ongaku-resource` 。

4. 运行 `kanban.exe` ，配置以上两个目录。


## 二、 `Kanban` 的使用

### 2.1 标记听歌历史

**A. 在 `主题页面`**
1. 点击第一列，选中主题
2. 点击翻页按钮，切换至 `专辑页面`

![](docs/readme_images/step_theme_page.png)

**B. 在 `专辑页面`**
![](docs/readme_images/step_album_page.png)

![](docs/readme_images/lossless.png)  资源状态：无损（`.flac`）  
![](docs/readme_images/lossy.png)     资源状态：有损（`.mp3`）  
![](docs/readme_images/partial.png)   资源状态：不完整  
![](docs/readme_images/missing.png)   资源状态：缺失  
![](docs/readme_images/missing.png) ![](docs/readme_images/metadata_state_0.8.png) ![](docs/readme_images/metadata_state_0.6.png) ![](docs) ![](docs/readme_images/metadata_state_0.4.png) ![](docs/readme_images/metadata_state_0.2.png)  
元数据状态：五种元数据信息是否存在。 (`album`, `catalog number`, `date`, `track title`, `track artist`)

![](docs/readme_images/click_here_to_pin_2.png)

**C. 切换至 `播放页面`**
1. 点击第一列，播放歌曲
2. 右键点击，标记歌曲
![](docs/readme_images/step_play_page.png)

**D. 回到 `播放页面`**  

你可以看到每个主题的收集进度、标记进度。
![](docs/readme_images/theme_mark_progress.png)


### 2.2 上架专辑

> [!WARNING]
`Ongaku-Risu` 仅接受 `.flac` 和 `.mp3` 音频格式。

**A. 准备步骤**
1. 作为样例，下载两张专辑  
[劇場版 星降る学園のクロニクル ～永遠のプラネタリウム～ 主題歌＆ボーカル集.zip](https://github.com/honoka-ishikawa-9/orisu/releases/download/qucik-start-example/Hoshifuru-Gakuen-Moive-Theme-Song.zip)  
[Shooting Star Chronicle.zip](https://github.com/honoka-ishikawa-9/orisu/releases/download/qucik-start-example/Hoshifuru-Gakuen-Shooting-Star-Chronicle.zip)
2. 在`主题界面`，选中主题：`星降る学園のクロニクル [星降学园编年史] [Hoshifuru Gakuen no Chronicle]`
3. 切换至 `专辑界面`

**B. 上架 《Shooting Star Chronicle》**
1. 点击窗口按钮，调整窗口大小。会更方便。
2. 选择专辑 `Shooting Star Chronicle`
3. 选择 3 个音轨。长按 `Ctrl` 键以多选。
4. 资源管理器选中 3 个音频文件，拖入界面中。

![](docs/readme_images/kanban_shelve_album.png)

**C. 上架 《劇場版 星降る学園のクロニクル ～永遠のプラネタリウム～ 主題歌＆ボーカル集》**
1. 选择专辑 `劇場版 星降る学園のクロニクル ～永遠のプラネタリウム～ 主題歌＆ボーカル集`
2. 资源管理器选中专辑文件夹文件，拖入界面中。

![](docs/readme_images/kanban_shelve_album_2.png)

### 2.3 `Kanban` 快捷键

![](docs/readme_images/kanban_shortcut.png)

|快捷键|功能|
|:-:|-|
|`Esc`|清空搜索框|
|`F5`|重新扫描文件，刷新界面|
|`` ` ``|专辑界面 调整封面透明度|
|`Tab`|切换界面|
|`Enter`|选中|
|`.`|定位当前的选中|
|`↑` `↓`|上一行/下一行|
|`←` `→`|播放界面，歌曲播放时前进/后退|
|`-`|播放界面，将歌曲标记为听过|
|`+`|播放界面，将歌曲标记为喜欢|


## 三、进阶使用

|程序|功能|
|:-:|-|
|`kanban`|`GUI` 界面（Windows 文件名为 `kanban.exe`）|
|`workbench`|`CLI` 工作台<br>1. 制作元数据文件<br>2. 合并元数据文件中重复专辑<br>3. 上架音频<br>4. 导出喜欢的歌曲<br>5. 归档专辑文件夹|
|`update`|更新|
|`hardlink_copy`|额外工具，硬链接克隆|
|`health_check`|额外工具，健康检查|
|`recode_text`|额外工具，重新编码文本文件|

### 3.1 关于主题元数据文件

**A. 元数据文件是 `TOML` 格式的文本文件。**  
易于阅读，易于编辑。  
一个样例是， [このはな綺譚 [此花亭奇谭] [Konohana Kitan].toml](https://raw.githubusercontent.com/honoka-ishikawa-9/orisu-metadata/refs/heads/main/metadata_file/%E3%81%93%E3%81%AE%E3%81%AF%E3%81%AA%E7%B6%BA%E8%AD%9A%20%5B%E6%AD%A4%E8%8A%B1%E4%BA%AD%E5%A5%87%E8%B0%AD%5D%20%5BKonohana%20Kitan%5D.toml)  

`7ab27212646985d282dddc6c70aecebf`  
专辑信息的哈希值，仅作为标识，可以随意修改，不能重复。  
`[1, "ココロニツボミ", "eufonius", 0]`   
曲目信息 `[音轨号, 标题, 艺术家, 标记]`  
标记  `0 = 未知, 1 = 已听, 2 = 喜欢`  

```toml
[7ab27212646985d282dddc6c70aecebf]
catalognumber = "LACM-14667"
date = "2017-10-25"
album = "ココロニツボミ / eufonius"
tracks = [
    [1, "ココロニツボミ", "eufonius", 0],
    [2, "はじめて", "eufonius", 0],
    [3, "ココロニツボミ (Instrumental)", "eufonius", 0],
    [4, "はじめて (Instrumental)", "eufonius", 0],
]
links = ["https://musicbrainz.org/release/3e3dba60-2f97-4bdf-ae4f-7377a1fcef11", "https://vgmdb.net/album/70620"]

```

**B. 强烈建议使用 `Git` 管理元数据文件目录。**
1. 云端备份。不会丢失个人的听歌标记。
2. 跟踪听歌标记变更。
![](/docs/readme_images/git_track_mdf.png)

**C. 按你喜欢的方式组织元数据文件。**
  
每个人喜欢的主题不一样，因此没有一种万能的分类方法适合所有人。   
按你喜欢的方式命名元数据文件，组织元数据文件目录   

一个样例是

```log
my_mdf_repo:.
  │
  ├─Anison
  │      ぴたテン [迷糊天使] [Pita-Ten].toml
  │      アイドルマスター [偶像大师] [THE IDOLM@STER].toml
  │      ...
  ├─Dojin
  │      おでんぱ☆スタジオ [Odenpa Studio].toml
  │      twinkle.toml
  │      ...
  ├─Artist
  │      HAPPY BIRTHDAY.toml
  │      鎖那 [锁那] [Sana].toml
  │      ...
  └─Vocaloid
          19's Sound Factory.toml
          DECO 27.toml
          ...
```

**D. 元数据文件目录结构决定了专辑音频文件目录结构**

举例说明  
假设你在 `kanban.exe` 中进行这样的配置  
`元数据文件目录` : `E:\music\my_mdf_repo`  
`专辑音频文件目录` : `E:\music\resource`  

假设你在元数据文件目录中这样组织文件  
```log
E:\music\my_mdf_repo\my_mdf_repo:.
  │
  ├─Anison
  │      ぴたテン [迷糊天使] [Pita-Ten].toml
         ...
```

那么据此，Orisu 会这样帮你组织专辑音频文件  

```log
E:\music\resource:.
  │
  ├─Anison
  │  │
  │  ├─ぴたテン [迷糊天使] [Pita-Ten]
  │  │  │
  │  │  ├─[LACM-4062] [2002-06-26] TVアニメーション『ぴたテン』キャラクターCDシリーズVol.2 Sigh, Sigh. 小星  釘宮理恵 [5]
  │  │  │     1. Sigh, Sigh..flac
  │  │  │     2. 小さな願い.flac
  │  │  │     3. 「マイネーム イズ 小星・植松！」.flac
  │  │  │     4. Sigh, Sigh. (off vocal).flac
  │  │  │     5. 小さな願い (off vocal).flac
  │  │  │  
```

### 3.2 获取主题元数据文件

> [!INFO]
命令行 输入 \q 退出

有许多种方法获取主题元数据文件  

1. `kanban.exe` -> 菜单 -> 搜索社区  
[orisu-metadata](https://github.com/honoka-ishikawa-9/orisu-metadata)  
在仓库中搜索社区维护的主题元数据文件   
2. 使用 `workbench.exe` 制作元数据文件
3. 手工编辑

|`workbench.exe` 支持的元数据网站||
|:-:|:-:|
|[MusicBrainz](https://musicbrainz.org/)|开放内容音乐数据库|
|[VGMdb](https://vgmdb.net/)|电子游戏音乐及动漫原声带的综合性数据库|
|[同人音楽info](https://www.dojin-music.info/)|日本同人音乐|
|[VocaDB](https://vocadb.net/)|Vocaloid|
|[last.fm](https://www.last.fm/)||
|[QQ音乐](https://y.qq.com/)|流媒体音乐平台|
|[网易云音乐](https://music.163.com/)|流媒体音乐平台|
|[amazon music](https://music.amazon.com/)|流媒体音乐平台|
|[Apple Music](https://music.apple.com/cn/new)|流媒体音乐平台|
|[Spotify](https://open.spotify.com/)|流媒体音乐平台|

### 3.3 上架音频

**A. 预处理**

**B. 批量上架**

### 3.4 导出喜欢的歌曲

### 3.5 归档专辑文件夹

支持 三种 `.zip`、`.rar` 或 `.7z`


## 四、开发者

### 4.1 源代码运行

```sh
git clone https://github.com/honoka-ishikawa-9/orisu.git

cd orisu

conda create -n ongaku python==3.15
conda activate ongaku

pip install -r requirements.txt

python src/workbench/main.py

```

### 4.2 `pyinstaller` 本机打包

```sh
conda activate ongaku

export PYTHONPATH="$PWD"
python -m PyInstaller "$PWD/orisu.spec" --distpath "$PWD/pyinstaller/dist" --workpath "$PWD/pyinstaller/build"
mkdir -p pyinstaller/dist/orisu/_internal/_assets pyinstaller/dist/orisu/_internal/_locales
cp -R assets/. pyinstaller/dist/orisu/_internal/_assets/
cp -R locales/. pyinstaller/dist/orisu/_internal/_locales/

```

以上命令适用于 Linux/macOS shell。Windows 请在 PowerShell 中运行：

```powershell
$env:PYTHONPATH = (Get-Location).Path
python -m PyInstaller "$PWD/orisu.spec" --distpath "$PWD/pyinstaller/dist" --workpath "$PWD/pyinstaller/build"
New-Item -ItemType Directory -Force pyinstaller/dist/orisu/_internal/_assets, pyinstaller/dist/orisu/_internal/_locales
Copy-Item -Path assets/* -Destination pyinstaller/dist/orisu/_internal/_assets -Recurse -Force
Copy-Item -Path locales/* -Destination pyinstaller/dist/orisu/_internal/_locales -Recurse -Force
New-Item -ItemType Directory -Force pyinstaller/dist/orisu/_internal/_bin
Copy-Item -Path bin/* -Destination pyinstaller/dist/orisu/_internal/_bin -Recurse -Force
```

正式发布的三个平台安装包由 `.github/workflows/build.yml` 在各自原生 runner 上构建。





