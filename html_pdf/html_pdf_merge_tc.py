from pypdf import PdfMerger
from ReportMain import dates
import settings

import html_pdf_canerr
import html_pdf_transf
import html_pdf_acc

date_1 = settings.date_start
date_2 = settings.date_stop

file_dates = dates.name_date_to_filename('', date_1, date_2)

tc_acc = '/Users/user/Downloads/tc{}.pdf'.format(file_dates.replace('.txt', ''))
tc_transf = '/Users/user/Downloads/transfers{}.pdf'.format(file_dates)
tc_canerr = '/Users/user/Downloads/canerr{}.pdf'.format(file_dates)
pdfs = [tc_acc, tc_transf, tc_canerr]

merger = PdfMerger()

for pdf in pdfs:
    merger.append(pdf)

merger.write(tc_acc)
merger.close()