''' SkepticalFox 2015-2018 '''
''' + ShadowyBandit 2020 '''

#####################################################################
# Addon Description

bl_info = {
    'name': 'BigWorld Model (.primitives)',
    'author': 'SkepticalFox+ShadowyBandit',
    'version': (1, 1, 1),
    'blender': (5, 0, 0),
    'location': 'File > Import-Export',
    'description': 'World of Warships BigWorld Model Import/Export plugin',
    'warning': 'In progress',
    'category': 'Import-Export',
}

#####################################################################
# Imports and Registration

import os
import bpy
from mathutils import Vector
from bpy_extras.io_utils import ImportHelper, ExportHelper
from .import_bw_primitives import BigWorldModelLoader
import math

# i18n
from . import i18n
LANG = bpy.context.preferences.view.language 
_ = lambda key: i18n.get_translation(LANG, key)

if __name__ == '__main__':  
    register()
        
def register():
    bpy.types.TOPBAR_MT_file_import.append(menu_func_import) #Importbar add option
    bpy.types.TOPBAR_MT_file_export.append(menu_func_export) #Exportbar add option
    bpy.utils.register_class(Import_From_ModelFile) #Register import addon
    bpy.utils.register_class(Export_ModelFile) #Register export addon
    bpy.types.Material.Vertex_Format = bpy.props.EnumProperty(      #Save vertex type for export
        name=_('IDS_FORMAT'),
        description=_('IDS_FORMAT_DESC'),
        items=[
            ('xyznuvtb', 'xyznuvtb', _('IDS_FORMAT_UVTB')),
            ('xyznuv2tb', 'xyznuv2tb', _('IDS_FORMAT_UV2TB')),
            ('xyznuvr', 'xyznuvr', _('IDS_FORMAT_UVR')),
            ('xyznuviiiwwtb', 'xyznuviiiwwtb', _('IDS_FORMAT_UVIIIWWTB')),
            ('xyznuv2itb', 'xyznuv2itb', _('IDS_FORMAT_UV2ITB')),
            ('xyznuviiiww', 'xyznuviiiww', _('IDS_FORMAT_UVIIIWW')),
            ('xyznuviiiwwr', 'xyznuviiiwwr', _('IDS_FORMAT_UVIIIWWR')),
            ('xyznuv', 'xyznuv', _('IDS_FORMAT_UV')),
        ],
        default='xyznuvtb'  # 必须设为 items 中的一个 identifier
    )
    bpy.types.Material.BigWorld_mfm_Path = bpy.props.StringProperty( #saves mfm path data, which contains extra rendering info
        name = _('IDS_MFM'),
        default = '',
        description = _('IDS_MFM_DESC')
    )
    bpy.utils.register_class(BigWorld_Material_Panel) #Register material subpanel addon

def unregister():
    bpy.types.TOPBAR_MT_file_import.remove(menu_func_import) #Importbar remove option
    bpy.types.TOPBAR_MT_file_export.remove(menu_func_export) #Exportbar remove option
    bpy.utils.unregister_class(BigWorld_Material_Panel) #Unregister material subpanel addon
    bpy.utils.unregister_class(Import_From_ModelFile) #Unregister import addon
    bpy.utils.unregister_class(Export_ModelFile) #Unregister export addon

#####################################################################
# Menu operators

def menu_func_import(self, context):
    self.layout.operator('import.model', text = _('IDS_MENU_IMPORT'))

def menu_func_export(self, context):
    self.layout.operator('export.model', text= _('IDS_MENU_EXPORT'))

#####################################################################
# BigWorld Material Panel

class BigWorld_Material_Panel(bpy.types.Panel):
    bl_label = 'BigWorld Material' #Name
    bl_idname = 'MATERIAL_PT_bigworld_material' #Id
    bl_space_type = 'PROPERTIES' #???
    bl_region_type = 'WINDOW' #???
    bl_options = {'DEFAULT_CLOSED'} #Normally closed
    bl_context = 'material' #Material tab

    def draw(self, context):
        mat = context.material #Material tab
        self.layout.prop(mat, 'Vertex_Format') #Add vertex type
        self.layout.prop(mat, 'BigWorld_mfm_Path') #mfm Path, just a placeholder

#####################################################################
# Import

class Import_From_ModelFile(bpy.types.Operator, ImportHelper):
    bl_idname = 'import.model' #Id
    bl_label = _('IDS_IMPORT_LABEL') #Label
    bl_description = _('IDS_IMPORT_DESC') #Discription

    filename_ext = '*.primitives;*.visual'
    filter_glob : bpy.props.StringProperty( 
        default = '*.primitives;*.visual',
        options = {'HIDDEN'}
    )

    import_empty : bpy.props.BoolProperty( #Checkbox
        name = _('IDS_IMPORT_EMPTY_NAME'),
        description = _('IDS_IMPORT_EMPTY_DESC'),
        default = True
    )

    import_models : bpy.props.BoolProperty( #Checkbox
        name = _('IDS_IMPORT_MODELS_NAME'),
        description = _('IDS_IMPORT_MODELS_DESC'),
        default = True
    )

    debug_mode : bpy.props.BoolProperty( #Checkbox
        name = _('IDS_IMPORT_DEBUG_NAME'),
        description = _('IDS_IMPORT_DEBUG_DESC'),
        default = False
    )

    load_bones : bpy.props.BoolProperty( #Checkbox
        name = _('IDS_IMPORT_BONE_NAME'),
        description = _('IDS_IMPORT_BONE_DESC'),
        default = False
    )

    new_visual_mode : bpy.props.BoolProperty( #Checkbox
        name = _('IDS_IMPORT_NEWVISUAL_NAME'),
        description = _('IDS_IMPORT_NEWVISUAL_DESC'),
        default = False
    )

    disp_x : bpy.props.FloatProperty( #Float box
        name = 'Position x',
        description = _('IDS_IMPORT_TEST_PROP'),
        default = 0.0
    )

    disp_y : bpy.props.FloatProperty( #Float box
        name = 'Position y',
        description = _('IDS_IMPORT_TEST_PROP'),
        default = 0.0
    )

    disp_z : bpy.props.FloatProperty( #Float box
        name = 'Position z',
        description = _('IDS_IMPORT_TEST_PROP'),
        default = 0.0
    )

    rot_x : bpy.props.FloatProperty( #Float box
        name = 'Rotation x',
        description = _('IDS_IMPORT_TEST_PROP'),
        default = 0.0,
        min = -180,
        max = 180
    )

    rot_y : bpy.props.FloatProperty( #Float box
        name = 'Rotation y',
        description = _('IDS_IMPORT_TEST_PROP'),
        default = 0.0,
        min = -180,
        max = 180
    )

    rot_z : bpy.props.FloatProperty( #Float box
        name = 'Rotation z',
        description = _('IDS_IMPORT_TEST_PROP'),
        default = 0.0,
        min = -180,
        max = 180
    )

    disp_z : bpy.props.FloatProperty( #Float box
        name = 'Position z',
        description = _('IDS_IMPORT_TEST_PROP'),
        default = 0.0
    )

    scale_x : bpy.props.FloatProperty( #Float box
        name = 'Scale x',
        description = _('IDS_IMPORT_TEST_PROP'),
        default = 1.0
    )

    scale_y : bpy.props.FloatProperty( #Float box
        name = 'Scale y',
        description = _('IDS_IMPORT_TEST_PROP'),
        default = 1.0
    )

    scale_z : bpy.props.FloatProperty( #Float box
        name = 'Scale z',
        description = _('IDS_IMPORT_TEST_PROP'),
        default = 1.0
    )

    def execute(self, context): #Main method
        print('='*48) #Divider
        print('[Import Info] Import %s' % os.path.basename(self.filepath)) #Filename info
        try:
            bw_model = BigWorldModelLoader()
            bw_model.load_from_file(self.filepath, self.import_empty, self.debug_mode,
                                    (self.disp_x, self.disp_y, self.disp_z),
                                    (self.rot_x*math.pi/180, self.rot_y*math.pi/180, self.rot_z*math.pi/180), #Convert from x radians to y radius
                                    (self.scale_x, self.scale_y, self.scale_z), 
                                    self.load_bones, self.new_visual_mode, self.import_models) #Convert the file
        except:
            self.report({'ERROR'}, 'Error in import %s!' % os.path.basename(self.filepath))
            import traceback
            traceback.print_exc()
            return {'CANCELLED'}
        return {'FINISHED'}

    def draw(self, context): #Edit the file import window
        layout = self.layout
        layout.prop(self, 'import_empty')
        layout.prop(self, 'import_models')
        layout.prop(self, 'debug_mode')
        layout.prop(self, 'load_bones')
        layout.prop(self, 'new_visual_mode')
        layout.prop(self, 'disp_x')
        layout.prop(self, 'disp_y')
        layout.prop(self, 'disp_z')
        layout.prop(self, 'rot_x')
        layout.prop(self, 'rot_y')
        layout.prop(self, 'rot_z')
        layout.prop(self, 'scale_x')
        layout.prop(self, 'scale_y')
        layout.prop(self, 'scale_z')

#####################################################################
# Empty Axes from Blender

def get_nodes_by_empty(obj, export_info, is_root=True):
    #Set name
    if is_root:
        node_name = 'Scene Root'
    else:
        node_name = os.path.splitext(obj.name)[0]
    #Add empty to recursive dictionary
    export_info[node_name] = {
        'loc': obj.location,
        'scale': obj.scale,
        'rotation': obj.rotation_euler,
        'children': {}
    }
    obj_models = [] #Children objects
    for child in obj.children:
        if (child.data is None) and isinstance(child, bpy.types.Object): #If is an empty object
            get_nodes_by_empty(child, export_info[node_name]['children'], False) #Add to dictionary
        elif isinstance(child.data, bpy.types.Mesh): #Else if a mesh object
            obj_models.append(child) #Add to array
    return obj_models #Return array for recursion

#####################################################################
# Export

class Export_ModelFile(bpy.types.Operator, ExportHelper):
    bl_idname = 'export.model'
    bl_label = _('IDS_EXPORT_LABEL')
    bl_description = _('IDS_EXPORT_NAME')

    filename_ext = '.temp_model'
    filter_glob : bpy.props.StringProperty( #Filter
        default = '*.temp_model',
        options = {'HIDDEN'}
    )

    debug_mode : bpy.props.BoolProperty( #Checkbox
        name = _('IDS_EXPORT_DEBUG_NAME'),
        description = _('IDS_EXPORT_DEBUG_DESC'),
        default = False
    )

    fix_mode : bpy.props.BoolProperty( #Checkbox
        name = _('IDS_EXPORT_FIX_NAME'),
        description = _('IDS_EXPORT_FIX_DESC'),
        default = True
     )
    
    fix_extension : bpy.props.BoolProperty( #Checkbox
        name = _('IDS_EXPORT_FIXEXT_NAME'),
        description = _('IDS_EXPORT_FIXEXT_DESC'),
        default = True
     )

    @classmethod
    def poll(self, context): #Check if selected object is a parent and is empty, otherwise export option is greyed out
        sel_obj = context.selected_objects
        if len(sel_obj) == 1:
            return (sel_obj[0].data is None) and isinstance(sel_obj[0], bpy.types.Object) and sel_obj[0].children
        return False

    def execute(self, context):
        obj = context.selected_objects[0] #Selected object, should only be Scene Root
        export_info = { #Array of empty nodes
            'nodes' : {}
        }
        obj_models = get_nodes_by_empty(obj, export_info['nodes']) #Select entire hierarchy

        if len(obj_models): #If meshes even exist
            bb_min = Vector((10000.0, 10000.0, 10000.0)) #Bounding box min
            bb_max = Vector((-10000.0, -10000.0, -10000.0)) #Bounding box max

            export_info['exporter_version'] = '%s.%s.%s' % bl_info['version'] #For .temp_model, save version of blender primitives exporter
            
            for obj_model in obj_models:
                if not obj_model.data.uv_layers: #If model does not have a uv layer
                    self.report({'ERROR'}, 'mesh.uv_layers is None')
                    if self.debug_mode:
                        print('[Export Error] mesh.uv_layers is None')
                    return {'CANCELLED'}

                if not len(obj_model.data.materials): #If model does not have a material
                    self.report({'ERROR'}, 'mesh.materials is None')
                    if self.debug_mode: 
                        print('[Export Error] mesh.materials is None')
                    return {'CANCELLED'}
                #Get min and max bounding box
                bb_min.x = min(obj_model.location.x + obj_model.bound_box[0][0], bb_min.x)
                bb_min.z = min(obj_model.location.y + obj_model.bound_box[0][1], bb_min.z)
                bb_min.y = min(obj_model.location.z + obj_model.bound_box[0][2], bb_min.y)

                bb_max.x = max(obj_model.location.x + obj_model.bound_box[6][0], bb_max.x)
                bb_max.z = max(obj_model.location.y + obj_model.bound_box[6][1], bb_max.z)
                bb_max.y = max(obj_model.location.z + obj_model.bound_box[6][2], bb_max.y)
            #Save bounding box dimensions
            export_info['bb_min'] = bb_min.to_tuple()
            export_info['bb_max'] = bb_max.to_tuple()
                
            from .export_bw_primitives import BigWorldModelExporter
                
            try:
                bw_exporter = BigWorldModelExporter()
                print('\n','='*48) #Divider
                bw_exporter.export(obj_models, self.filepath, export_info, self.debug_mode,self.fix_mode,self.fix_extension)
            except:
                self.report({'ERROR'}, 'Error in import %s!' % os.path.basename(self.filepath))
                import traceback
                traceback.print_exc()
                return {'CANCELLED'}
        # print('='*48) #Divider
        print('[Export Info] Export %s' % os.path.basename(self.filepath)) #Filename info
        return {'FINISHED'}
 
    def draw(self, context): #Modify export window
        layout = self.layout
        layout.prop(self, 'debug_mode')
        layout.prop(self, 'fix_mode')
        layout.prop(self, 'fix_extension')
