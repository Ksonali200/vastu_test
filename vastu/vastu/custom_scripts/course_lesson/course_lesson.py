
import frappe


def validate_lesson_courese(doc, method):
    if doc.custom_course_video_link:
        data = """<iframe width ='75%' height='600px'
                src='https://video-player.vastucorp.com/?videoUrl=https://vastu.frappe.cloud{0}'
                title='Embedded Content'
                frameborder='0'
                style='border-radius: var(--border-radius-lg)'
                allow='accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture'
                allowfullscreen>
                </iframe>""".format(doc.custom_course_video_link)
        print(".....................",data)        
        doc.body = data
        

  

        
       
        
		    