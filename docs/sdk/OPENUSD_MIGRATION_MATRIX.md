# OpenUSD 迁移矩阵

原验证仅指源项目。所有行 USD 验证均为 NOT_RUN，禁止直接暴露。

|ID|接口|原后端|原验证|Gap|迁移|
|---|---|---|---|---|---|
|scene.asset.assemble|0.1.0|blender|tested|1|USD adapter|
|geo.contour.round|0.1.0|portable|tested|3|portable reuse|
|geo.curve.cubic|0.1.0|portable|tested|3|portable reuse|
|geo.surface.loft|0.1.0|portable|tested|3|portable reuse|
|geo.surface.revolve|0.1.0|portable|tested|3|portable reuse|
|geo.surface.padded|0.1.0|portable|tested|4|portable reuse|
|geo.mesh.refine|0.1.0|portable|tested|12,17|portable reuse|
|geo.curve.stitch|0.1.0|portable|tested|14,15|portable reuse|
|geo.field.fade|0.1.0|portable|tested|11|portable reuse|
|geo.field.pressure|0.1.0|portable|tested|10,11|portable reuse|
|geo.field.fold|0.1.0|portable|tested|18|portable reuse|
|mat.params.fabric|0.1.0|portable|tested|20,21,22|portable reuse|
|mat.uv.rotate|0.1.0|portable|tested|23|portable reuse|
|mat.uv.project|0.1.0|portable|tested|16,29|portable reuse|
|qa.data.compare|0.1.0|portable|tested|6|portable reuse|
|geo.mesh.create|0.1.0|blender|tested|6|USD adapter|
|qa.mesh.inspect|0.1.0|blender|tested|6,7|USD adapter|
|mat.graph.weave|0.1.0|blender|tested|20,21,22,23,24,26,27,29|OpenDCC reuse candidate|
|mat.graph.cloth|0.1.0|blender|tested|26,27|OpenDCC reuse candidate|
|mat.graph.attributes|0.1.0|blender|tested|16|USD adapter|
|render.job.configure|0.1.0|blender|tested|9|USD adapter|
|scene.version.manifest|0.1.0|blender|tested|1|USD adapter|
|render.job.optix|0.1.0|blender|rendered|9|defer|
|scene.asset.assembly|internal|blender-recipe|integration|1,2|defer|
|scene.layout.sofa|internal|recipe|integration|5|defer|
|geo.field.apply|internal|recipe|integration|10,11,12,18|defer|
|geo.curve.sweep|internal|blender-recipe|integration|14,15|defer|
|qa.scene.explode|internal|blender-recipe|historical|8|defer|
|camera.studio.pose|internal|blender-recipe|integration|9|defer|
|env.studio.world|internal|blender-recipe|integration|9|defer|
|mat.binding.sofa|internal|blender-recipe|integration|16,26,29|defer|
|mat.pattern.wood|internal|blender-recipe|integration|24,25|defer|
|mat.pattern.yarn|internal|blender-recipe|historical|28|defer|
|qa.image.render|internal|blender-recipe|integration|9|defer|
|geo.deform.lattice|—|—|unverified|13|OpenDCC reuse candidate|
|geo.surface.subdiv|—|—|unverified|17|OpenDCC reuse candidate|
|geo.curve.transport|—|—|unverified|14|independent compute|
|geo.binding.remap|—|—|unverified|15|independent compute|
|sim.cloth.solve|—|—|unverified|19|independent compute|
|sim.rigid.contact|—|—|unverified||OpenDCC reuse candidate|
|anim.keys.evaluate|—|—|unverified||defer|
|anim.motion.retarget|—|—|unverified||defer|
|char.rig.skeleton|—|—|unverified||defer|
|char.skin.weights|—|—|unverified||defer|
|env.layout.scatter|—|—|unverified||USD adapter|
|fx.volume.smoke|—|—|unverified||defer|
|fx.particle.emit|—|—|unverified||defer|
|mat.surface.displace|—|—|unverified|28|USD adapter|
|mat.graph.portable|—|—|unverified|20,21,22,23,24,25,26,27,28,29|OpenDCC reuse candidate|
|io.usd.primvars|—|—|unverified|16|USD adapter|
|io.usd.shade|—|—|unverified|26|USD adapter|
|io.usd.mesh|—|—|unverified|1,3,6,9|USD adapter|
|qa.image.temporal|—|—|unverified||independent compute|
|mat.aging.state|0.2.0|portable|tested|30|portable reuse|
|mat.aging.exposure|0.2.0|portable|tested|31,32|portable reuse|
|mat.aging.spill|0.2.0|portable|tested|31,33|portable reuse|
|mat.aging.masks|0.2.0|portable|tested|30,31,32,33|portable reuse|
|mat.aging.surface|0.2.0|blender|tested|30,33,34|USD adapter|
|geo.aging.fibers|0.2.0|blender|tested|31,35|defer|
|geo.damage.seam|0.3.0|portable|tested|36|portable reuse|
|geo.damage.tear|0.3.0|portable|tested|37|portable reuse|
|geo.damage.stitch_break|0.3.0|portable|tested|36|portable reuse|
|geo.damage.loose_fiber|0.3.0|portable|tested|38|portable reuse|
|geo.damage.fray|0.3.0|portable|tested|38|portable reuse|
|geo.damage.layer_exposure|0.3.0|blender|tested|37,38|defer|
|mat.damage.edge|0.3.0|blender|tested|37,39|USD adapter|
|scene.project.load|0.4.0|portable|tested|40|portable reuse|
|scene.asset.publish|0.4.0|portable|tested|41|portable reuse|
|scene.asset.resolve|0.4.0|portable|tested|41|portable reuse|
|scene.graph.validate|0.4.0|portable|tested|41|portable reuse|
|scene.shot.compose|0.4.0|portable|tested|42|portable reuse|
|scene.shot.publish|0.4.0|portable|tested|41|portable reuse|
|scene.shot.lock|0.4.0|portable|tested|41|portable reuse|
|render.sequence.run|0.4.0|portable|tested|40|portable reuse|
|qa.image.feedback|0.4.0|portable|tested|47|portable reuse|
|env.panel.build|0.4.0|blender|tested|43|USD adapter|
|camera.lens.create|0.4.0|blender|tested|44|USD adapter|
|camera.light.group|0.4.0|blender|tested|45|USD adapter|
|scene.link.build|0.4.0|blender|tested|42|USD adapter|
|scene.shot.stage|0.4.0|blender|tested|42|USD adapter|
|render.shot.run|0.4.0|blender|tested|46|defer|
|mat.history.fields|0.1.0|portable|tested|48|portable reuse|
|geo.history.settle|0.1.0|portable|tested|49|portable reuse|
|geo.history.tree|0.1.0|blender|tested|49|defer|
|mat.surface.patina|0.1.0|blender|tested|50|USD adapter|
|render.mode.diagnostic|0.1.0|blender|tested|51|defer|
|render.job.cpu|0.1.0|blender|tested|51|defer|
|qa.image.critique|0.1.0|portable|tested|52|portable reuse|
|geo.core.form|0.1.0|portable|tested|53|portable reuse|
|mat.panel.unwrap|0.1.0|portable|tested|54|portable reuse|
|sim.cloth.relax|0.1.0|blender|tested|55|independent compute|
|geo.seam.bind|0.1.0|blender|tested|56|defer|
|mat.yarn.offset|0.1.0|blender|tested|57|USD adapter|
|render.quality.capture|0.1.0|blender|tested|58|defer|
|mat.source.verify|0.1.0|portable|tested|59|portable reuse|
|geo.uv.metrics|0.1.0|portable|tested|60|portable reuse|
|mat.surface.bind_pair|0.1.0|blender|rendered|61|USD adapter|
