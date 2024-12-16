
import frappe


def validate_lesson_courese(doc, method):
    if doc.custom_course_video_link:
        data = """<iframe width ='75%' height='600px' controlsList="nodownload"
                src={0}
                title='Embedded Content'
                frameborder='0'
                style='border-radius: var(--border-radius-lg)'
                allow='accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture'
                allowfullscreen>
                </iframe>""".format("https://video-player.vastucorp.com/video-player.html?videoUrl=https://vastu.frappe.cloud"+doc.custom_course_video_link)

          
        doc.body = data

    if doc.custom_file_link:
        data1 = """<embed 
                    src={0}
                    type="application/pdf" width="100%" height="600px" />""".format(doc.custom_file_link)
            
        doc.body = data1


def on_update_lc(doc,method):    
    if doc.quiz_id:
        quizID = frappe.get_doc("LMS Quiz", doc.quiz_id)
        quizID.db_set("course", doc.course)
        quizID.db_set("lesson",doc.name)
        frappe.db.commit()

        