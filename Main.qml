import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts
import Flight 1.0
Rectangle {
 id: win
 width:1380; height:850
 property var st: bridge.state
 property color bg: st.light?"#e9f3fa":"#081727"
 property color panel: st.light?"#ffffff":"#11263b"
 property color edge: st.light?"#cbddea":"#274158"
 property color ink: st.light?"#102944":"#e2f1ff"
 property color muted: st.light?"#4e687e":"#99b5cd"
 property color sky: st.light?"#007aa2":"#5de0ff"
 property color highlight: st.light?"#d8f1ff":"#194661"
 property string device: "…"
 property string pos:"点击添加航点  ·  拖动平移"
 property bool globe:false
 property bool planeSat:st.maps[0]
 property bool globeSat:st.maps[1]
 property bool sat:globe?globeSat:planeSat
 property bool leftOn:true
 property bool rightOn:true
 property bool listOn:true
 property var hits:[]
 property string statusText:""
 property string toast:""
 property var colNames:["航点","纬度","经度","航段 / "+st.unit,"初始 → 终止真航向","用时","偏离","跳过可省"]
 color:bg
 Behavior on bg {ColorAnimation{duration:260}}
 Behavior on panel {ColorAnimation{duration:260}}
 Behavior on ink {ColorAnimation{duration:260}}
 Behavior on muted {ColorAnimation{duration:260}}
 Behavior on edge {ColorAnimation{duration:260}}
 Behavior on sky {ColorAnimation{duration:260}}
 function act(op,s){bridge.act(op,s===undefined?"":String(s))}
 component Txt:Text {
    color:win.ink;font.pixelSize:13;font.family:"Microsoft YaHei UI"
    textFormat:Text.PlainText;elide:Text.ElideRight;verticalAlignment:Text.AlignVCenter
 }
 component Small:Txt {font.pixelSize:12;color:win.muted}
 component Title:Txt {font.pixelSize:15;font.bold:true}
 component Btn:Button {
    id:b
    property bool active:false
    property string glyph:''
    hoverEnabled:true;implicitHeight:32;implicitWidth:Math.max(32,caption.implicitWidth+20)
    opacity:enabled?1:.43
    background:Rectangle{radius:6;color:b.down?win.highlight:b.active?"#107fb9":b.hovered?win.highlight:win.bg;border.color:b.active?"#29aacc":b.hovered?win.sky:win.edge;Behavior on color{ColorAnimation{duration:120}}}
    contentItem:Txt{id:caption;text:b.glyph.length ? b.glyph + '  ' + b.text : b.text;horizontalAlignment:Text.AlignHCenter;color:b.active?"white":win.ink}
 }
 component Field:TextField{
    id:field
    implicitHeight:34;selectByMouse:true;leftPadding:9;rightPadding:8
    color:win.ink;placeholderTextColor:win.muted;font.pixelSize:13
    background:Rectangle{color:win.bg;radius:6;border.color:field.activeFocus?win.sky:win.edge}
 }
 component Divider:Rectangle{width:parent.width;height:1;color:win.edge}
 component Pane:Rectangle{color:win.panel;clip:true}
 component Grip:Rectangle{implicitWidth:5;implicitHeight:5;color:SplitHandle.hovered||SplitHandle.pressed?win.sky:win.edge}
 Connections {
    target:bridge
    function onMessage(t){win.toast=t;clearMsg.restart()}
    function onResetMode(){mode.currentIndex=0;query.clear();win.hits=[]}
 }
 Timer{id:clearMsg;interval:4800;onTriggered:win.toast=""}
 Shortcut{sequence:"Ctrl+Z";onActivated:win.act("undo")}
 Shortcut{sequence:"Ctrl+Y";onActivated:win.act("redo")}
 Shortcut{sequence:"Ctrl+O";onActivated:win.act("open")}
 Shortcut{sequence:"Ctrl+S";onActivated:win.act("save")}
 ColumnLayout {
  anchors.fill:parent;spacing:1
  Pane{
   Layout.fillWidth:true;Layout.preferredHeight:58
   RowLayout{
    anchors.fill:parent;anchors.leftMargin:16;anchors.rightMargin:14;spacing:6
    Txt{text:"✈";font.pixelSize:25;color:win.sky}
    Title{text:win.width<1070?"FRA":"Flight Route Analyzer";font.pixelSize:17}
    Item{Layout.fillWidth:true}
    Btn{text:"规划";onClicked:win.leftOn=!win.leftOn}
    Btn{text:"分析";onClicked:win.rightOn=!win.rightOn}
    Btn{text:"航段";onClicked:win.listOn=!win.listOn}
    Item{implicitWidth:7}
    Btn{text:"撤销";enabled:st.undo;onClicked:win.act("undo")}
    Btn{text:"重做";enabled:st.redo;onClicked:win.act("redo")}
    Btn{text:"打开";onClicked:win.act("open")}
    Btn{text:"保存 / 导出";active:true;onClicked:win.act("save")}
    Btn{objectName:"theme";glyph:"◐";text:st.light?"深色":"浅色";onClicked:win.act("theme")}
    Btn{objectName:"settings";glyph:"⚙";text:"设置";onClicked:settings.open()}
   }
  }
  SplitView{
   Layout.fillHeight:true;Layout.fillWidth:true;orientation:Qt.Vertical
   handle:Grip{}
   SplitView{
    SplitView.fillHeight:true;SplitView.minimumHeight:250
    handle:Grip{}
    Pane{
     visible:win.leftOn
     SplitView.preferredWidth:win.width<1100?224:263;SplitView.minimumWidth:216;SplitView.maximumWidth:win.width*.36
     Flickable{
      anchors.fill:parent;contentWidth:width;contentHeight:plan.height+32;clip:true;boundsBehavior:Flickable.StopAtBounds
      ScrollBar.vertical:ScrollBar{}
      Column{
       id:plan;x:14;y:14;width:parent.width-28;spacing:9
       Title{text:"航路规划"}
       Field{id:query;objectName:"search";width:parent.width;placeholderText:"ICAO / IATA / 名称 / 纬度,经度"
        onTextEdited:findTimer.restart()
        onAccepted:win.act("add",text)
       }
       Timer{id:findTimer;interval:140;onTriggered:win.hits=bridge.find(query.text)}
       ListView{
        id:matches;width:parent.width;height:Math.min(138,count*36);visible:count>0;clip:true;model:win.hits
        delegate:Btn{width:matches.width;height:35;text:modelData;onClicked:win.act("pick",index);ToolTip.text:text;ToolTip.visible:hovered}
        ScrollBar.vertical:ScrollBar{}
       }
       RowLayout{
        width:parent.width
        ComboBox{id:mode;Layout.fillWidth:true;implicitHeight:32;model:["自动添加","设为起点","设为终点","选中后插入","替换选中点"]
         onCurrentIndexChanged:win.act("mode",currentIndex)
         palette.button:win.bg;palette.buttonText:win.ink;palette.text:win.ink;palette.window:win.panel;palette.base:win.bg
        }
        Btn{objectName:"add";text:"添加";onClicked:win.act("add",query.text)}
       }
       Txt{width:parent.width;color:win.sky;font.bold:true;text:st.names.length?st.names[0]+"   →   "+(st.ready?st.names[st.names.length-1]:"…")+"     "+st.names.length+" 点":"先选择起点和终点"}
       TextArea{id:batch;width:parent.width;height:64;placeholderText:"WSSS DCT VHHH ZGNN\n或 12.5,108 18,110";wrapMode:TextEdit.Wrap;selectByMouse:true;color:win.ink;placeholderTextColor:win.muted;font.pixelSize:13;clip:true;background:Rectangle{color:win.bg;radius:6;border.color:win.edge}}
       Row{spacing:4
        Btn{text:"载入";onClicked:win.act("parse",batch.text)}
        Btn{objectName:"demo";text:"示例";onClicked:win.act("parse","MPTO DCT ZSAM")}
        Btn{text:"清空";onClicked:win.act("clear")}
       }
       Divider{}
       Title{text:"航线图层"}
       Repeater{
        model:["WGS84 最短线","球面大圆","恒向线","当前航路","原始航路"]
        delegate:RowLayout{
         width:plan.width;height:24;spacing:6
         Rectangle{width:14;height:14;radius:4;border.color:win.muted;color:st.layers[index]?["#1ecba2","#ab97ff","#ffb653","#30caff","#fa718e"][index]:win.bg}
         Txt{text:modelData;Layout.fillWidth:true}
         Small{text:st.lengths[index]}
         TapHandler{onTapped:win.act("layer",index)}
        }
       }
       Btn{width:parent.width;text:"将当前设为原始航线";enabled:st.ready;onClicked:win.act("base")}
       Divider{}
       Title{text:"飞行参数"}
       Grid{
        columns:2;width:parent.width;columnSpacing:8;rowSpacing:6
        Repeater{
         model:["真空速 kt","固定地速 kt","风速 kt","风向 °T","高度 ft","滑行 min","爬升 min","下降 min"]
         delegate:Column{
          width:(plan.width-8)/2;spacing:3
          Small{text:modelData}
          Field{width:parent.width;text:String(st.flight[index]);validator:DoubleValidator{bottom:0;top:100000;locale:"C"}
           onEditingFinished:{win.act("flight",index+","+text);text=String(st.flight[index])}
          }
         }
        }
       }
       Small{width:parent.width;wrapMode:Text.WordWrap;text:st.model+" · 地速填 0 使用真空速。滑行、爬升和下降时间额外计入。"}
      }
     }
    }
    Rectangle{
     SplitView.fillWidth:true;SplitView.minimumWidth:250;color:win.bg
     FlightMap{id:chart;objectName:"chart";anchors.fill:parent;onLocation:t=>win.pos=t;onBackend:t=>win.device=t}
     Row{
      x:12;y:12;spacing:6
      Btn{objectName:"globe";glyph:"◎";active:win.globe;text:win.globe?"2D 平面":"3D 地球";onClicked:{win.globe=!win.globe;chart.globe(win.globe)}}
      Btn{objectName:"baseMap";glyph:"▧";text:win.sat?(win.globe?"深蓝地球":"轮廓图"):"卫星图"
       onClicked:{
        if(win.globe)win.globeSat=!win.globeSat
        else win.planeSat=!win.planeSat
        chart.basemap(win.sat)
       }
      }
      Btn{text:"全航线";onClicked:chart.fit()}
     }
     Column{
      anchors.right:parent.right;anchors.top:parent.top;anchors.margins:12;spacing:5
      Btn{text:"+";onClicked:chart.step(1)}
      Btn{text:"−";onClicked:chart.step(-1)}
     }
     Rectangle{anchors.left:parent.left;anchors.bottom:parent.bottom;anchors.margins:10;width:coords.implicitWidth+18;height:27;radius:5;color:win.panel
      Small{id:coords;anchors.centerIn:parent;text:win.pos}
     }
    }
    Pane{
     visible:win.rightOn;SplitView.minimumWidth:205;SplitView.preferredWidth:win.width<1100?213:258;SplitView.maximumWidth:win.width*.35
     Flickable{anchors.fill:parent;contentWidth:width;contentHeight:metrics.height+30;clip:true;boundsBehavior:Flickable.StopAtBounds
      ScrollBar.vertical:ScrollBar{}
      Column{
       id:metrics;x:15;y:13;width:parent.width-30;spacing:10
       RowLayout{width:parent.width;Title{text:"实时分析";Layout.fillWidth:true} Btn{objectName:"unit";text:st.unit;onClicked:win.act("unit")}}
       Small{text:"当前航程"}
       Txt{font.pixelSize:29;font.bold:true;color:win.sky;text:st.total+" "+st.unit;width:parent.width}
       Repeater{
        model:st.stats
        delegate:RowLayout{width:metrics.width;height:21;Small{text:modelData[0];Layout.fillWidth:true}Txt{text:modelData[1];font.bold:index===4}}
       }
       Small{width:parent.width;wrapMode:Text.Wrap;text:st.baselineNote?st.baselineNote:st.ready?"额外航程相对最短线，航程和时间变化相对原始航线。":"点击地图或搜索机场开始规划。"}
       Divider{}
       Title{text:"绕行分析"}
       Small{width:parent.width;wrapMode:Text.Wrap;visible:!st.tips.length;text:"暂无明显绕行。拖动航点可查看变化。"}
       Repeater{
        model:st.tips
        delegate:Column{width:metrics.width;spacing:6
         Txt{width:parent.width;text:modelData[2];wrapMode:Text.Wrap}
         Btn{text:"确认跳过此点";onClicked:win.act("del",modelData[1])}
        }
       }
      }
     }
    }
   }
   Pane{
    visible:win.listOn;SplitView.minimumHeight:92;SplitView.preferredHeight:Math.min(189,win.height*.24);SplitView.maximumHeight:win.height*.5
    ColumnLayout{
     anchors.fill:parent;anchors.margins:10;spacing:4
     RowLayout{Layout.fillWidth:true
      Repeater{model:win.colNames;Small{text:modelData;Layout.preferredWidth:index===4?150:90;Layout.fillWidth:true}}
      Small{text:"顺序 / 删除";Layout.preferredWidth:112}
     }
     ListView{
      id:table;Layout.fillWidth:true;Layout.fillHeight:true;clip:true;model:st.legs;ScrollBar.vertical:ScrollBar{}
      delegate:Rectangle{
       property int rowIndex:index;property var cells:modelData
       id:line;width:table.width;height:38;color:st.sel===index?win.highlight:win.panel
       MouseArea{anchors.fill:parent;onClicked:win.act("select",line.rowIndex)}
       RowLayout{
        anchors.fill:parent
        Repeater{model:line.cells;Txt{text:modelData;Layout.preferredWidth:index===4?150:90;Layout.fillWidth:true;color:index===0?win.sky:win.ink}}
        Row{Layout.preferredWidth:112;spacing:3
         Btn{text:"↑";height:28;onClicked:win.act("up",line.rowIndex)}
         Btn{text:"↓";height:28;onClicked:win.act("down",line.rowIndex)}
         Btn{text:"×";height:28;onClicked:win.act("del",line.rowIndex)}
        }
       }
      }
     }
    }
   }
  }
  Pane{Layout.fillWidth:true;Layout.preferredHeight:29
   RowLayout{anchors.fill:parent;anchors.leftMargin:14;anchors.rightMargin:14
    Small{text:win.device.indexOf("CPU")===0?"软件地图":"Vulkan   /   "+win.device;Layout.fillWidth:true}
    Small{text:(win.sat?"NASA Blue Marble":win.globe?"GeoNames CC BY 4.0":"Natural Earth")+"    ·    OurAirports     /     WGS84     ·     仅供模拟飞行"}
   }
  }
 }
 Popup{
  id:settings;anchors.centerIn:parent;width:440;height:415;modal:true;padding:20
  background:Rectangle{radius:12;color:win.panel;border.color:win.edge}
  onOpened:win.statusText=bridge.status()
  Timer{interval:1200;running:settings.visible;repeat:true;onTriggered:win.statusText=bridge.status()}
  Column{
   width:parent.width;spacing:12
   Title{text:"本地机场及导航台"}
   Small{width:parent.width;height:52;wrapMode:Text.Wrap;text:win.statusText}
   Row{spacing:8;Btn{text:"联网补充机场";onClicked:win.act("refresh")} Btn{text:"导入 OurAirports CSV";onClicked:win.act("db")}}
   Divider{}
   Title{text:"Google Maps 浏览器预览"}
   Small{width:parent.width;wrapMode:Text.Wrap;text:"仅在点击预览时打开系统浏览器。密钥用 Windows DPAPI 单独保存。"}
   Field{id:key;width:parent.width;echoMode:TextInput.Password;placeholderText:"输入 Maps JavaScript API 密钥"}
   Row{spacing:6
    Btn{text:"保存密钥";enabled:key.text.length>0;onClicked:{win.act("key",key.text);key.clear()}}
    Btn{text:"移除";onClicked:win.act("key","")}
    Btn{text:"预览当前航线";onClicked:win.act("google")}
   }
   Btn{objectName:"closeSettings";width:parent.width;text:"关闭";onClicked:settings.close()}
  }
 }
 Popup{
  id:notice;visible:win.toast.length>0;x:(win.width-width)/2;y:win.height-height-40;z:100
  background:Rectangle{color:"#143d59";radius:8;border.color:"#59c5e1"}
  contentItem:Txt{color:"white";text:win.toast;width:Math.min(win.width-100,implicitWidth);wrapMode:Text.Wrap}
 }
}
