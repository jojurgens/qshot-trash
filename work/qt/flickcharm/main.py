from __future__ import division
from PyQt4.QtCore import *
from PyQt4.QtGui import *
from PyQt4.QtWebKit import *
import random
import traceback
import sys

from flickcharm import *
from qshot.qsix import range2

ITEM_WIDTH = 300
ITEM_HEIGHT = 30

class TextItem(QGraphicsItem):
    def __init__(self, str):
        QGraphicsItem.__init__(self)
        list = str.split()
        self.str1 = list[0]
        self.str2 = list[1]
        self.font1 = QFont("Lucida Grande")
        self.font2 = QFont("Lucida Grande")
        self.font1.setBold(True)
        self.font1.setPixelSize(ITEM_HEIGHT // 2)
        self.font2.setPixelSize(ITEM_HEIGHT // 2)
        self.offset = QFontMetrics(self.font1).width(self.str1) + 15

    def boundingRect(self):
        return QRectF(0, 0, ITEM_WIDTH, ITEM_HEIGHT)

    def paint(self, painter, option, widget):
        if option.state & QStyle.State_Selected:
            painter.fillRect(self.boundingRect(), QColor(0, 128, 240))
            painter.setPen(Qt.white)
        else:
            painter.setPen(Qt.lightGray)
            painter.drawRect(self.boundingRect())
            painter.setPen(Qt.black)
        painter.setFont(self.font1)
        painter.drawText(QRect(10, 0, self.offset, ITEM_HEIGHT),
                         Qt.AlignVCenter, self.str1)
        painter.setFont(self.font2)
        painter.drawText(QRect(self.offset, 0, ITEM_WIDTH, ITEM_HEIGHT),
                         Qt.AlignVCenter, self.str2)


def colorPairs(max):
    # capitalize the first letter
    colors = []
    for c in QColor.colorNames():
        colors.append(str(c[0]).upper() + str(c)[1:])

    # combine two colors, e.g. "lime skyblue"
    combinedColors = []
    num = len(colors)
    for i in range2(num):
        for j in range2(num):
            combinedColors.append("%s %s" % (colors[i], colors[j]))

    # randomize it
    colors = []
    while len(combinedColors):
        i = random.randint(0, len(combinedColors) - 1)
        colors.append(combinedColors[i])
        del(combinedColors[i])
        if len(colors) == max:
            break

    return colors

if __name__=='__main__':
    with open('loremipsum.html','w') as f:
        text = """Lorem ipsum dolor sit amet, consectetur adipiscing elit. Aliquam non vestibulum sem. Pellentesque aliquam, metus ac rutrum sollicitudin, ligula ante faucibus massa, vel venenatis erat erat gravida eros. Donec ac dolor sed tortor vulputate scelerisque facilisis blandit nulla. Curabitur consectetur nisl orci, imperdiet tincidunt lectus vestibulum sed. Cum sociis natoque penatibus et magnis dis parturient montes, nascetur ridiculus mus. Donec quis mattis sapien, eu eleifend eros. Vestibulum pharetra velit ut nulla convallis sollicitudin. Duis vitae odio nunc. Suspendisse luctus semper porttitor. Aenean dolor erat, fermentum id efficitur id, faucibus at nisi. Phasellus gravida sapien libero, in mattis mauris sodales eget. Etiam mattis fermentum nulla id fermentum.
<br><br>
Nunc pharetra placerat viverra. Fusce ac tristique sem. Nunc bibendum eget nulla ac condimentum. Aenean ornare, lorem sit amet viverra placerat, augue est cursus purus, nec fringilla velit felis sit amet sapien. Etiam venenatis neque sed luctus pulvinar. Nullam condimentum, nibh vitae tincidunt pretium, sapien arcu aliquam metus, at pharetra erat dolor eget metus. Morbi vel justo neque. Nam quis magna purus. Morbi ac nisl quis odio vulputate facilisis. Donec ut eros sit amet ligula iaculis aliquam. Vivamus iaculis feugiat lectus, vel placerat nibh tristique et. Praesent sem odio, maximus a lorem nec, volutpat viverra massa. Maecenas rhoncus nisi nec tortor dignissim semper.
<br><br>
Pellentesque sapien sapien, rhoncus sit amet libero in, fermentum ornare diam. Aenean viverra condimentum arcu, sit amet finibus nibh feugiat et. In pulvinar sed eros eu varius. Mauris sit amet mattis sapien. Quisque a congue nisi. Integer non vestibulum quam. Vivamus quis nulla ut magna accumsan imperdiet.
<br><br>
Nunc dignissim, dui in rutrum scelerisque, ante est lacinia nulla, egestas elementum odio ipsum eu massa. Morbi aliquam elit metus, sed accumsan tortor accumsan ut. Curabitur ultricies odio libero, vel feugiat neque pellentesque vel. Suspendisse id felis eu diam tincidunt aliquam ac id urna. Morbi quis congue nulla. Proin vel ante id mi pellentesque facilisis non egestas velit. Praesent interdum, enim luctus dictum porta, purus dolor luctus ipsum, ut egestas quam diam nec neque. Pellentesque habitant morbi tristique senectus et netus et malesuada fames ac turpis egestas. Maecenas vitae ex tortor. Fusce consectetur suscipit justo, in varius ante ultrices vel. Cras id consectetur turpis. Aenean vitae imperdiet nisl, id rutrum sapien.
<br><br>
Nulla condimentum facilisis lectus eu accumsan. In consectetur vulputate ultrices. Suspendisse potenti. Cras nisi tellus, blandit ut lectus ut, malesuada vulputate risus. Proin cursus nibh mi, ac egestas est blandit quis. Praesent rutrum, sem vel euismod feugiat, urna velit elementum orci, id feugiat ipsum sapien nec diam. Donec lorem magna, rutrum vel purus at, auctor luctus nulla. Nulla mi dolor, malesuada quis massa vitae, aliquet volutpat nunc. Sed fringilla varius enim, ut consequat justo. Quisque sed dolor ac sapien pharetra pretium. Nam lacinia, diam vitae porttitor hendrerit, augue mauris sagittis ipsum, a consectetur quam metus et mi.
<br><br>
"""
        text = ''.join(['%i<br>'%i for i in range2(1000)])
        f.write(text)

if __name__ == "__main__":
    app = QApplication(sys.argv)

    colors = colorPairs(5000)
    scene = QGraphicsScene()
    scene.setItemIndexMethod(QGraphicsScene.NoIndex)
    i = 0
    for c in colors:
        item = TextItem(c)
        scene.addItem(item)
        item.setPos(0, i * ITEM_HEIGHT)
        item.setFlag(QGraphicsItem.ItemIsSelectable, True)
        i += 1

    scene.setItemIndexMethod(QGraphicsScene.BspTreeIndex)

    canvas = QGraphicsView()
    canvas.setScene(scene)
    canvas.setRenderHints(QPainter.TextAntialiasing)
    canvas.setFrameShape(QFrame.NoFrame)
    canvas.setWindowTitle("Flickable Canvas")
    canvas.show()

    #web = QWebView()
    #web.setUrl(QUrl("loremipsum.html"))
    #web.setWindowTitle("Flickable Web View")
    #web.show()

    charm = FlickCharm()
    charm.activateOn(canvas)
    #charm.activateOn(web)

    sys.exit(app.exec_())
